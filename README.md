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
2. **Backend:** FastAPI receives requests and coordinates the analysis process.
3. **GitHub API:** Repository metadata and related information are collected.
4. **Analysis Modules:** Evaluate the seven repository quality parameters.
5. **Security Engine:** Runs the integrated security scanners.
6. **Scoring Engine:** Calculates the overall repository score.
7. **Recommendation Engine:** Generates suggestions based on identified weaknesses.
8. **Database:** PostgreSQL stores repository and analysis records.
9. **Dashboard:** React and Recharts display the results.

## Project Structure

```text
GitScan/
│
├── backend/
│   ├── routes/
│   │   └── analysis_routes.py
│   ├── services/
│   ├── security/
│   ├── tests/
│   ├── utils/
│   └── main.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── README.md
└── .gitignore
```

*Note: This is a simplified representation of the project structure.*

## Installation and Setup

### Quick start: run everything with Docker

Docker is the simplest way to run the whole application locally. The published
images and a private Postgres instance are pulled automatically, and the
backend creates its own tables on first start.

```bash
docker compose up -d
```

Open `http://localhost:8080` for the dashboard and `http://localhost:8000/docs`
for the API. The backend container has the full image, so CodeQL is enabled.
CodeQL needs roughly 8 GB of free RAM on the host; the container is capped at
6 GB. See [docs/deployment.md](docs/deployment.md#6-one-command-local-stack) for
build-from-source and reset commands.

### Prerequisites

Install the following before running the project:

- Python 3.10 or later
- Node.js and npm
- Docker Desktop (recommended) or a PostgreSQL server
- Git
- Required security scanning tools

### 1. Clone the Repository

```bash
git clone https://github.com/shreyarai2102/gitscan.git
cd gitscan
```

### 2. Backend Setup

Create and activate a virtual environment if one does not already exist:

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

Configure the required database and environment variables according to your local setup.

Start the backend:

```bash
uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed in your terminal.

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

See [docs/deployment.md](docs/deployment.md) for the Render, Vercel, Supabase,
local Docker worker, and one-command local stack runbook.

## Testing

GitScan uses Pytest for backend testing.

Run the tests from the project root:

```bash
pytest backend/tests/
```

The tests cover backend functionality, repository analysis, and recommendation logic.

## Current Limitations

- Currently supports public GitHub repositories.
- Analysis depends on information available through the GitHub REST API.
- Very large repositories may require additional processing time.
- Security scanner findings may require manual verification.
- The recommendation engine currently uses predefined rules rather than AI-generated recommendations.
- The scoring model can be further refined using larger datasets and additional evaluation criteria.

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
- [MySQL Documentation](https://dev.mysql.com/doc/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [pip-audit Documentation](https://pypi.org/project/pip-audit/)
- [Gitleaks Documentation](https://github.com/gitleaks/gitleaks)
- [CodeQL Documentation](https://codeql.github.com/docs/)

---

**GitScan – Making GitHub Repository Analysis Simpler, Smarter, and More Structured.**
