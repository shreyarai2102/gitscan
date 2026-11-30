# GitScan – GitHub Repository Quality & Analytics Platform

GitScan is a web-based GitHub Repository Analysis Platform that evaluates the quality, maintenance, collaboration, and security of public GitHub repositories.

It collects repository information using the GitHub REST API, analyzes different quality parameters, calculates an overall score out of 100, and generates recommendations to help developers improve their repositories.

## Features

- **Repository Analysis:** Analyze public GitHub repositories using their URLs.
- **Activity Analysis:** Evaluate repository commits and development activity.
- **Maintenance Analysis:** Examine repository maintenance and update patterns.
- **Documentation Analysis:** Evaluate README files and other documentation.
- **Community Analysis:** Analyze repository engagement and community-related information.
- **Collaboration Analysis:** Examine contributors and collaboration activity.
- **Testing Analysis:** Evaluate the availability of tests and testing-related files.
- **Security Analysis:** Scan repositories using automated security tools.
- **Recommendation Engine:** Generate rule-based suggestions based on analysis results.
- **Interactive Dashboard:** Display analysis results using charts and visualizations.
- **Database Integration:** Store repository and analysis records using PostgreSQL.
- **API Documentation:** Explore and test backend endpoints through Swagger UI.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite |
| Charts | Recharts |
| HTTP Client | Axios |
| Backend | Python, FastAPI |
| API Communication | GitHub REST API |
| Data Processing | Pandas, NumPy |
| Database | PostgreSQL (Supabase in production, local Postgres with Compose) |
| ORM | SQLAlchemy |
| Security Scanning | Bandit, pip-audit, Gitleaks, CodeQL |
| Testing | Pytest |
| Deployment | Vercel (static frontend), Render (API), Supabase (Postgres), Docker/GHCR images |

## Security Tools

GitScan integrates four security tools to identify potential security issues in public repositories.

| Tool | Purpose |
|---|---|
| Bandit | Detects common security issues in Python source code. |
| pip-audit | Identifies known vulnerabilities in Python dependencies. |
| Gitleaks | Detects exposed secrets and credentials. |
| CodeQL | Performs static code analysis to identify potential security vulnerabilities. |

Security findings are normalized and classified by severity. Test and fixture findings are distinguished from application code findings when calculating the security score.

## Repository Scoring Model

GitScan evaluates repositories using seven parameters.

| Parameter | Weight |
|---|---:|
| Activity | 20 |
| Maintenance | 20 |
| Documentation | 15 |
| Community | 15 |
| Collaboration | 10 |
| Testing | 10 |
| Security | 10 |
| **Total** | **100** |

The overall score represents the weighted evaluation of the repository across these parameters.

## System Architecture

The project follows a frontend-backend architecture.

1. **Frontend:** Users enter a GitHub repository URL and view the analysis results.
2. **Backend:** FastAPI accepts requests, writes a job to the database and returns a job ID. No scan runs inside the HTTP request.
3. **GitHub API:** Repository metadata and related information are collected.
4. **Worker:** A local Docker worker claims queued jobs from the same database, runs the scanners and writes progress and results back. In the all-local Compose stack the API runs jobs inline instead.
5. **Analysis Modules:** Evaluate the seven repository quality parameters.
6. **Security Engine:** Runs the integrated security scanners.
7. **Scoring Engine:** Calculates the overall repository score.
8. **Recommendation Engine:** Generates suggestions based on identified weaknesses.
9. **Database:** PostgreSQL stores repository and analysis records.
10. **Dashboard:** React and Recharts display the results.

## Project Structure

```text
GitScan/
│
├── backend/
│   ├── database/
│   ├── routes/
│   ├── security/
│   ├── services/
│   ├── tests/
│   ├── utils/
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── main.py
│   └── worker.py
│
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
│
├── docs/
│   ├── deployment.md
│   └── DEMO_FOR_BEGINNERS.md
│
├── .github/workflows/
│   ├── ci.yml
│   ├── db-keepalive.yml
│   └── publish-images.yml
│
├── docker-compose.yml            # whole local stack, one command
├── docker-compose.worker.yml     # CodeQL worker for the deployed API
├── docker-compose.build.yml      # build images from source
├── .env.example
├── README.md
└── .gitignore
```

*Note: This is a simplified representation of the project structure.*

## Installation and Setup

### Prerequisites

- **Docker Desktop** (recommended) — includes Docker Compose and runs the whole
  stack with one command.
- **Python 3.12+** and **Node.js 22+** — only needed for a manual setup without
  Docker. The published Docker images use Python 3.15 and Node 26.
- **Git**.
- **Scanner binaries** — Bandit, pip-audit, Gitleaks and CodeQL. These are already
  bundled in the `full` Docker image; you only install them for a manual setup.

### 1. Clone the Repository

```bash
git clone https://github.com/shreyarai2102/gitscan.git
cd gitscan
```

### 2. Quick start: run everything with Docker

Docker is the simplest way to run the whole application locally. The published
images and a private Postgres instance are pulled automatically, and the
backend creates its own tables on first start.

```bash
docker compose up -d
```

The database is selected by `DATABASE_URL` in the root `.env`, which both the
API and the local worker read. With no `.env`, the bundled `db` service is used.
To use Supabase instead, copy `.env.example` to `.env` and set `DATABASE_URL`
to the session-mode pooler URL.

Open `http://localhost:8080` for the dashboard and `http://localhost:8000/docs`
for the API. The backend container has the full image, so CodeQL is enabled.
CodeQL needs roughly 8 GB of free RAM on the host; the container is capped at
6 GB. See [docs/deployment.md](docs/deployment.md#6-one-command-local-stack) for
build-from-source and reset commands.

### 3. Manual setup (without Docker)

Create and activate a virtual environment:

```bash
python -m venv backend/.venv
```

For Windows PowerShell:

```powershell
.\backend\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r backend/requirements.txt
```

Copy `backend/.env.example` to `backend/.env` and set at least `DATABASE_URL`
(a PostgreSQL connection string using `localhost` for a host database). The
Docker path instead uses the root `.env.example`, where `DATABASE_URL` is the
single switch shared by the API and worker containers. Useful optional values
are `GITHUB_TOKEN` for a higher GitHub API rate limit, `ALLOWED_ORIGINS` for the
browser origin, and `JOB_EXECUTION_MODE` (`inline` runs scans locally; `worker`
only queues them).
Tables are created automatically at startup.

Start the backend:

```bash
uvicorn backend.main:app --reload
```

Backend URL: `http://127.0.0.1:8000`

In another terminal, build the frontend. Set `VITE_API_BASE_URL` to the backend
URL (Vite bakes it into the bundle at build time):

```bash
cd frontend
npm ci
npm run dev
```

Open the local frontend URL printed in the terminal.

### Offline demo mode

GitScan normally reads every value from the GitHub REST API. For an offline
demo, it can fall back to the sample responses in `backend/fixtures` for the
bundled `octocat/Hello-World` repository. The dashboard then shows a banner so
the data is clearly marked as sample data.

| `GITHUB_OFFLINE_MODE` | Behaviour |
|---|---|
| `auto` | Try GitHub first, then use fixtures when the connection fails. |
| `always` | Never call GitHub; always use fixtures. |
| `off` | Never use fixtures (network-only behaviour). |

The local Docker Compose stack defaults to `auto`. For a manual backend setup,
set the value in `backend/.env`. Only repositories with a directory under
`backend/fixtures` are supported; see
[backend/fixtures/README.md](backend/fixtures/README.md) to add another one.

## API Documentation

GitScan uses FastAPI to provide REST API endpoints. Analysis runs as a
background job so a long scan never blocks the HTTP request.

**Submit an analysis**

```http
POST /api/analyze
Content-Type: application/json

{"repo_url": "https://github.com/psf/requests"}
```

A successful submission returns `202 Accepted` and a job ID:

```json
{"job_id": "...", "status": "queued"}
```

**Poll for the result**

```http
GET /api/analyze/{job_id}
```

The response contains `status` (`queued`, `running`, `completed` or `failed`),
`stage`, `progress`, `result` and `error`. Poll every 2–5 seconds until the
job reaches a terminal state.

In the deployed setup `JOB_EXECUTION_MODE=worker`: the API only queues jobs and
a local Docker worker claims them from the same database. The all-local Compose
stack uses `inline` mode instead. A `429` response means either the hourly rate
limit was reached or the job queue is full; the response's `detail` field says
which one.

**Health and readiness**

```text
GET /health
GET /ready
```

`/health` is a liveness probe; `/ready` verifies the database connection.

**Swagger Documentation**

```text
http://127.0.0.1:8000/docs
```

Swagger UI allows developers to explore and test the available API endpoints.

## Deployment

Production runs the frontend as a static site on Vercel, the API on Render
(Free), and Postgres on Supabase. CodeQL runs in a local Docker worker that
claims jobs from Supabase; the hosted API only queues jobs and serves polling.

| Component | Location |
|---|---|
| Frontend | `https://gitscan.vercel.app` |
| API | `https://gitscan-api.onrender.com` |
| Database | Supabase Postgres (session-mode pooler) |
| Worker | Local Docker container: `docker compose -f docker-compose.worker.yml up -d` |

The API and the local worker both read `DATABASE_URL` from the root `.env`, so
the same one-line switch selects Supabase or the local Compose `db` service.

The free Render service sleeps after 15 idle minutes, so the first request can
take about a minute. Scans only run while the local worker is up.

- Full runbook: [docs/deployment.md](docs/deployment.md)
- Step-by-step demo guide: [docs/DEMO_FOR_BEGINNERS.md](docs/DEMO_FOR_BEGINNERS.md)
- Local fallback with no hosted services: `docker compose up -d`, then open
  `http://localhost:8080`.

## Testing

GitScan uses Pytest for backend testing.

Run the tests from the project root:

```bash
pytest backend/tests/
```

The tests cover backend functionality, repository analysis, job queueing, and
worker behavior. CI also builds the frontend, validates both Compose files,
builds and scans both Docker images, and audits Python and npm dependencies.

## Current Limitations

- Currently supports public GitHub repositories.
- Analysis depends on information available through the GitHub REST API.
- Very large repositories may require additional processing time.
- Security scanner findings may require manual verification.
- The recommendation engine currently uses predefined rules rather than AI-generated recommendations.
- The scoring model can be further refined using larger datasets and additional evaluation criteria.
- The free Render service sleeps after 15 minutes of inactivity; the first request after idle takes about a minute.
- In the deployed setup, scans only run while the local Docker worker is running.

## Future Scope

- AI-powered personalized recommendations.
- AI-based repository quality prediction.
- Repository comparison and ranking.
- Historical score tracking.
- Automated PDF reports.
- Advanced code quality analysis.
- Private repository support.
- Enhanced collaboration analytics.

## Project Team

Developed as a B.Tech Computer Science and Engineering Minor Project.

## References

- [GitHub REST API Documentation](https://docs.github.com/en/rest)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Python Documentation](https://docs.python.org/3/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [pip-audit Documentation](https://pypi.org/project/pip-audit/)
- [Gitleaks Documentation](https://github.com/gitleaks/gitleaks)
- [CodeQL Documentation](https://codeql.github.com/docs/)

---

**GitScan – Making GitHub Repository Analysis Simpler, Smarter, and More Structured.**
