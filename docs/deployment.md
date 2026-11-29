# GitScan deployment runbook

Production uses React/Vite on Vercel, the FastAPI API on Render (Free), and
Supabase Postgres. CodeQL runs on a local Docker worker so the free Render
instance never has to scan anything. A separate one-command Compose stack runs
the whole application locally, independent of Render, Vercel and Supabase.

## Architecture

```text
Production/demo
Browser
  └─ Vercel: static React/Vite site
       └─ HTTPS + CORS → Render free web service (slim image, worker mode)
                            ├─ writes queued analysis jobs
                            ├─ serves job status for polling
                            └─ Supabase Postgres (session-mode pooler)
Local Docker worker (full image, no inbound port)
  └─ claims queued jobs from Supabase → Bandit / Gitleaks / pip-audit / CodeQL

Local fallback — `docker compose up -d`
Browser → http://localhost:8080 (published frontend image)
        → http://localhost:8000 (published full backend image, inline mode)
        → local Postgres container
```

Analysis is asynchronous. `POST /api/analyze` returns a job ID immediately and
the browser polls `GET /api/analyze/{job_id}`. In worker mode the API only
writes and reads job rows, so scans never occupy an HTTP request.

## 1. Supabase

1. Create a free project and save the database password.
2. Open **Connect** in the dashboard and copy the **session-mode pooler**
   string (port 5432). The direct connection is IPv6-only on the free plan.
3. Percent-encode any reserved characters in the password.
4. Set `DATABASE_URL` to that URL in the root `.env` and on the Render service.
   The root `.env` is the single switch read by both the API and the local
   worker; see `.env.example` for the local-`db` alternative.
5. Add the same URL as the repository secret `SUPABASE_DATABASE_URL` so the
   daily keep-alive workflow prevents the 7-day inactivity pause.

Tables are created automatically at startup by `create_tables.py`.

## 2. GitHub Container Registry

The publish workflow pushes three public images on every merge to `main`:

| Image | Tag | Contents |
|---|---|---|
| `ghcr.io/shreyarai2102/gitscan-backend` | `slim` | Bandit, Gitleaks, pip-audit |
| `ghcr.io/shreyarai2102/gitscan-backend` | `full` | Slim plus CodeQL |
| `ghcr.io/shreyarai2102/gitscan-frontend` | `latest` | Static Nginx bundle, built with `VITE_API_BASE_URL=http://localhost:8000` |

Each image also gets a commit-SHA tag. Public repositories can publish public
GHCR packages; if the packages are private, add a `read:packages` token to the
Render service and to Docker on the worker machine.

## 3. Render (API only)

Render Free provides 0.1 CPU / 512 MB RAM, 750 instance-hours per month, spins
down after 15 minutes of inactivity, and wakes in about a minute. That is
enough for an API that only queues and polls jobs. CodeQL stays on the local
worker, where 8 GB of RAM is available.

Deploy the API with the Render MCP or in the dashboard:

| Setting | Value |
|---|---|
| Service type | Web service |
| Repository | `https://github.com/shreyarai2102/gitscan`, branch `main` |
| Runtime | Docker |
| Docker context | `backend` |
| Dockerfile path | `backend/Dockerfile` |
| Plan / region | Free / Singapore (closest to the Supabase project) |
| `PORT` | `8000` — matches the image CMD and its health check |
| Auto-deploy | yes |

The Render MCP tool builds from the repository Dockerfile (it cannot pull a
prebuilt registry image), which produces the slim image because
`INSTALL_CODEQL` defaults to false. In the dashboard you may instead choose
**Existing Image** and use `ghcr.io/shreyarai2102/gitscan-backend:slim` plus a
custom Docker command that binds `$PORT`.

Environment variables:

| Variable | Value |
|---|---|
| `DATABASE_URL` | Same value as the root `.env` switch (Supabase pooler URL) |
| `ALLOWED_ORIGINS` | `https://gitscan.vercel.app` |
| `ALLOW_VERCEL_PREVIEWS` | `true` |
| `JOB_EXECUTION_MODE` | `worker` |
| `JOB_QUEUE_SIZE` | `4` |
| `GITHUB_TOKEN` | Fine-grained token, public-repo read only (optional) |
| `SKIP_CREATE_TABLES` | `false` (schema is created automatically) |

Optionally set the Render health check path to `/health`. The image already
has a Docker health check against port 8000.

The public URL is `https://gitscan-api.onrender.com` or the URL Render assigns.
Verify with `/health` and `/ready` before pointing Vercel at it.

## 4. Local Docker worker (hybrid)

The split is database-backed: the API writes queued jobs to Supabase and the
worker claims them with an atomic update. No inbound port, tunnel, or public IP
is needed on your machine.

1. Install Docker Desktop and enable **Start Docker Desktop when you sign in**.
2. Set `DATABASE_URL` in the root `.env` (copy `.env.example` if needed). This
   is the single database switch for the API and this worker: use the Supabase
   pooler URL for the hybrid setup, or the bundled local `db` URL to claim
   local jobs. Optionally copy `.env.worker.example` to `.env.worker` for
   worker-only settings such as `GITHUB_TOKEN`. `.gitignore` keeps both files
   out of Git.
3. Start the worker:

   ```bash
   docker compose -f docker-compose.worker.yml up -d
   docker compose -f docker-compose.worker.yml logs -f
   ```

   When `DATABASE_URL` points at the local `db` service, start the main stack
   (`docker compose up -d`) first so `db` exists on the shared Compose network.

   It uses `ghcr.io/shreyarai2102/gitscan-backend:full`, so CodeQL is already
   installed. It has no published ports and no host volumes.
4. Make sure the Render API has `JOB_EXECUTION_MODE=worker`. It then only
   accepts requests, writes jobs, and serves polling reads.
5. Keep the worker running during a demo; jobs submitted while it is down stay
   `queued` and are claimed as soon as it returns.

### Verify the split

```bash
curl https://gitscan-api.onrender.com/health
curl -X POST https://gitscan-api.onrender.com/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"repo_url":"https://github.com/psf/requests"}'
docker compose -f docker-compose.worker.yml logs -f
```

The logs should show `Claimed job <id>` followed by `Finished job <id>` while
the browser polls the job to `completed`.

### Operational notes

- If the PC sleeps or Docker stops, jobs remain `queued`; the API returns `429`
  once the shared queue is full.
- The worker retries stale `running` jobs from a previous container start and
  marks them failed after `WORKER_STALE_MINUTES`.
- Only public repositories are downloaded and scanned. The worker runs as the
  unprivileged `gitscan` user with dropped capabilities, a temporary filesystem
  for scan data, and no access to the Docker socket or host files.

## 5. Vercel

1. Import the GitHub repository with the Vercel Git integration.
2. Set **Root Directory** to `frontend`.
3. Framework preset: Vite. Build command: `npm run build`. Output: `dist`.
   Node version: 22.
4. Set `VITE_API_BASE_URL` for Production and Preview to the Render URL,
   for example `https://gitscan-api.onrender.com`. Trigger a fresh production
   deployment after changing it — Vite bakes it into the bundle at build time.
5. Only `main` is mapped to production; branches get preview URLs. No Vercel
   Functions are used, so function duration limits do not apply.

The Render free service wakes in about a minute after 15 idle minutes. The
frontend uses a 65-second health check and retries transient poll failures, so
a cold start is shown as a “waking up” state instead of a permanent offline
banner.

## 6. One-command local stack

This stack is a fallback when Render, Vercel, or Supabase is unavailable. It
uses its own Postgres and the published `full` image, so CodeQL runs locally
with no separate worker. The bundled `db` service is selected by `DATABASE_URL`
in the root `.env`; setting that one value to the Supabase pooler URL makes the
API and worker use Supabase instead.

```bash
docker compose up -d
docker compose logs -f backend
```

- Frontend: `http://localhost:8080`
- Backend: `http://localhost:8000` (`/docs` for Swagger UI)
- Database: private to the Compose network, initialized on first start

The backend entrypoint waits for the database and runs `create_tables.py`, so
no manual setup is required. CodeQL needs roughly 8 GB of RAM available on the
host; the backend container is capped at 6 GB. If Docker Desktop reports an
unhealthy backend, check the container logs before assuming a code failure.

Other commands:

```bash
docker compose ps                 # service health
docker compose down               # stop, keep the database volume
docker compose down -v            # stop and delete local data

# Build from this checkout instead of pulling GHCR images:
docker compose -f docker-compose.yml -f docker-compose.build.yml up --build
```

The root `.env.example` documents the `DATABASE_URL` switch and the optional
`GITHUB_TOKEN` and `LOCAL_DB_PASSWORD` values. Copy it to `.env` to change
them; `.env` is gitignored.

## 7. Verify

Set the API URL once, then run the same flow against either environment:

```bash
export API=https://gitscan-api.onrender.com   # or http://localhost:8000

curl $API/health
curl $API/ready

curl -X POST $API/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"repo_url":"https://github.com/psf/requests"}'

curl $API/api/analyze/<JOB_ID>
```

The job moves from `queued` to `running` to `completed`, with `stage` and
`progress` changing between scanners. In hybrid mode the worker log shows the
claim and completion; in the local stack the backend runs the scan inline.

## 8. Rollback

- **Backend:** pick a previous deployment in Render and redeploy it, or point
  the service at an earlier commit SHA. The local worker does not change.
- **Frontend:** use Vercel's deployment list to promote a previous deployment.
- **Database:** schema changes are additive (`create_all`); there is no
  destructive migration at this stage.

## 9. Troubleshooting

| Symptom | Cause | Action |
|---|---|---|
| Wrong database is used | `DATABASE_URL` in the root `.env` points at the other target | Set it to the local `db` URL or the Supabase pooler URL, then recreate the containers |
| Frontend shows “backend offline” | Render free service is asleep | Wait about a minute; the health check retries automatically |
| `/ready` returns 503 | Supabase unreachable or paused | Resume the project in the dashboard; check the pooler URL |
| Jobs stuck in `queued` | Local worker stopped or PC asleep | Start the worker container; it claims pending jobs on wake |
| Jobs marked `failed` after 30 min | Worker disappeared mid-scan | Expected stale recovery; resubmit |
| `429` on submit | Queue is full | Wait for the current scan to finish |
| Local backend unhealthy | Host lacks RAM for the 6 GB limit | Free memory or reduce `CODEQL_RAM_MB`; check `docker compose logs backend` |
| Local ports unavailable | 8000 or 8080 already in use | Stop the conflicting service or change the host port mappings |
