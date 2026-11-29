# GitScan deployment runbook

This document covers the production setup: React/Vite on Vercel, FastAPI on
RunPod, and Postgres on Supabase.

## Architecture

```text
Browser
  └─ Vercel: static React/Vite site
       └─ HTTPS + CORS → RunPod HTTP proxy (port 8000)
                            └─ FastAPI pod
                               ├─ GitHub REST API
                               ├─ repo download + safe ZIP extraction
                               ├─ Bandit / Gitleaks / pip-audit / CodeQL
                               └─ Supabase Postgres (session-mode pooler)
GitHub → GitHub Actions → GHCR images → RunPod pulls the image
GitHub → Vercel Git integration → production and preview deployments
```

Analysis is asynchronous. `POST /api/analyze` returns a job ID immediately and
the browser polls `GET /api/analyze/{job_id}`. This is required because the
RunPod HTTP proxy times out requests after 100 seconds.

## 1. Supabase

1. Create a free project and save the database password.
2. Open **Connect** in the dashboard and copy the **session-mode pooler**
   string (port 5432, user `postgres.<project-ref>`). The direct connection is
   IPv6-only on the free plan; RunPod containers are IPv4-only.
3. Percent-encode any reserved characters in the password.
4. Add the resulting URL as the `DATABASE_URL` variable on the RunPod pod.
5. Add the same URL as the repository secret `SUPABASE_DATABASE_URL` so the
   daily keep-alive workflow can prevent the 7-day inactivity pause.

Tables are created automatically at pod startup by `create_tables.py`.

## 2. GitHub Container Registry

Merging to `main` publishes three images:

| Image | Tag | Contents |
|---|---|---|
| `ghcr.io/shreyarai2102/gitscan-backend` | `slim` | Bandit, Gitleaks, pip-audit |
| `ghcr.io/shreyarai2102/gitscan-backend` | `full` | Slim plus CodeQL |
| `ghcr.io/shreyarai2102/gitscan-frontend` | `latest` | Static Nginx bundle |

Each image also gets a commit-SHA tag. Public repositories can publish public
GHCR packages; check the package visibility in the GitHub sidebar. If the
packages are private, add a `read:packages` token to the RunPod template.

The published frontend image points at `http://localhost:8000`. Vercel builds
the frontend separately from source with its own `VITE_API_BASE_URL`.

## 3. RunPod

1. Create a pod from a template with image
   `ghcr.io/shreyarai2102/gitscan-backend:slim` (or `:full` for CodeQL).
2. Expose HTTP port **8000**.
3. Container disk: **20 GB**. No network volume is needed.
4. CPU/RAM:
   - Slim: 2 vCPU / 4 GB.
   - Full CodeQL: 4 vCPU / 8 GB minimum, 8 vCPU / 16 GB for large repos.
5. Set environment variables:

   | Variable | Value |
   |---|---|
   | `DATABASE_URL` | Supabase session-mode pooler URL |
   | `GITHUB_TOKEN` | Fine-grained token, public-repo read only |
   | `ALLOWED_ORIGINS` | `https://<your-project>.vercel.app` |
   | `ALLOW_VERCEL_PREVIEWS` | `true` |
   | `ENABLE_CODEQL` | `true` only for the full image |
   | `CODEQL_RAM_MB` | `4096` |
   | `CODEQL_THREADS` | `2` |
   | `JOB_QUEUE_SIZE` | `4` |
   | `JOB_EXECUTION_MODE` | `worker` for the hybrid setup; `inline` when the pod runs scanners itself |

6. The public URL is `https://<POD_ID>-8000.proxy.runpod.net`.
   **Use Stop/Start, never Terminate.** Stop preserves the pod ID, the proxy
   URL, and the cached image. Terminating changes all three and requires a
   Vercel environment variable update.
7. Start the pod roughly a minute before a demo. A cold start pulls the image
   and creates tables; the first scan is ready once `/health` and `/ready`
   both return `ok`.
8. Stop the pod after the demo to avoid burning credits. RunPod has no
   permanent free tier; billing is per-second against credits.

## 4. Vercel

1. Import the GitHub repository with the Vercel Git integration.
2. Set **Root Directory** to `frontend`.
3. Framework preset: Vite. Build command: `npm run build`. Output: `dist`.
   Node version: 22.
4. Add the environment variable `VITE_API_BASE_URL` for Production and
   Preview: `https://<POD_ID>-8000.proxy.runpod.net`.
5. Deploy. Only `main` should be mapped to production; branches get preview
   URLs. No Vercel Functions are used, so function duration limits do not
   apply.

Hobby limits (100 GB transfer, 1M CDN requests, 100 deployments/day) are
ample. Hobby is for personal, non-commercial use.

## 5. Verify

```bash
curl https://<POD_ID>-8000.proxy.runpod.net/health
curl https://<POD_ID>-8000.proxy.runpod.net/ready

curl -X POST https://<POD_ID>-8000.proxy.runpod.net/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"repo_url":"https://github.com/psf/requests"}'

curl https://<POD_ID>-8000.proxy.runpod.net/api/analyze/<JOB_ID>
```

The job should move from `queued` to `running` to `completed`, with `stage`
and `progress` changing between scanners.

## 6. Rollback

- **Backend:** change the RunPod template image tag back to a previous
  commit-SHA tag and restart the pod with Stop/Start.
- **Frontend:** use Vercel's deployment list to promote a previous deployment
  to production.
- **Database:** schema changes are additive (`create_all`); there is no
  destructive migration at this stage.

## 7. Troubleshooting

| Symptom | Cause | Action |
|---|---|---|
| `524` from the proxy | A request exceeded 100 seconds | Use the async job API; do not call the old synchronous flow |
| Frontend shows "backend offline" | Pod is stopped | Start the pod; the URL stays the same |
| `/ready` returns 503 | Supabase unreachable or paused | Resume the project in the dashboard; check the pooler URL |
| Jobs stuck in `queued` | No worker after a restart | Restart the pod; stale jobs are marked failed at startup |
| `429` on submit | Queue is full | Wait for the current scan to finish |
| Jobs stay `queued` in hybrid mode | Local worker is stopped or the PC is asleep | Start the worker container; it claims pending jobs on wake |

## 8. Hybrid local worker (recommended)

Running CodeQL on your own machine keeps the expensive scanner off RunPod while
the API stays public on the pod. The split is database-backed: the API writes
queued jobs to Supabase, and the local worker claims them with an atomic update.
No inbound port, tunnel, or public IP is needed on your machine.

### Setup

1. Install Docker Desktop and enable **Start Docker Desktop when you sign in**.
2. Copy `.env.worker.example` to `.env.worker` and set `DATABASE_URL` and
   `GITHUB_TOKEN`. The committed `.gitignore` keeps this file out of Git.
3. Start the worker:

   ```bash
   docker compose -f docker-compose.worker.yml up -d
   docker compose -f docker-compose.worker.yml logs -f
   ```

   The container uses `ghcr.io/shreyarai2102/gitscan-backend:full`, so CodeQL
   is already installed. It has no published ports and no host volumes.
4. On the RunPod pod, use the `slim` image and set `JOB_EXECUTION_MODE=worker`.
   The pod then only accepts requests, writes jobs, and serves polling reads.
5. Start the pod shortly before a demo. The worker container is already
   running and picks up queued jobs immediately.

### Verify the split

```bash
curl https://<POD_ID>-8000.proxy.runpod.net/health
curl -X POST https://<POD_ID>-8000.proxy.runpod.net/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"repo_url":"https://github.com/psf/requests"}'
docker compose -f docker-compose.worker.yml logs -f
```

The logs should show `Claimed job <id>` followed by `Finished job <id>`, while
the browser polls the job to `completed`.

### Operational notes

- If the PC sleeps or Docker stops, jobs stay `queued` and the worker claims
  them when it returns. The API returns `429` once the shared queue is full.
- The worker retries stale `running` jobs from a previous container start and
  marks them failed after `WORKER_STALE_MINUTES`.
- Only public repositories are downloaded and scanned. The worker runs as the
  unprivileged `gitscan` user with dropped capabilities, a temporary filesystem
  for scan data, and no access to the Docker socket or host files.
- To fall back to pod-only execution, change `JOB_EXECUTION_MODE` to `inline`,
  switch the pod back to the `full` image, and stop the local container.
