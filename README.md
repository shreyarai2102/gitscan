# GitScan

GitScan is a GitHub Repository Analysis Platform that analyzes public GitHub repositories and provides useful insights about their activity, documentation, testing, security, collaboration, and overall repository quality.

The project uses the GitHub REST API to collect repository data, processes the data through different analysis modules, calculates scores, generates recommendations, and stores the analysis results in a MySQL database.

---

## Features

- GitHub repository URL validation
- Repository metadata analysis
- Commit and activity analysis
- Issue analysis
- Pull request analysis
- Contributor analysis
- Documentation analysis
- Testing detection
- Basic security analysis
- Repository scoring
- Automated recommendations
- MySQL database storage
- REST API using FastAPI
- React-based frontend
- Swagger API documentation
- Automated backend testing using Pytest
- API testing using Postman

---

## Project Architecture

The basic flow of GitScan is:

```text
GitHub Repository URL
        |
        v
   URL Validation
        |
        v
    GitHub API
        |
        v
   Data Collection
        |
        v
 Analysis Modules
        |
        +---- Activity
        +---- Issues
        +---- Pull Requests
        +---- Contributors
        +---- Documentation
        +---- Testing
        +---- Security
        |
        v
      Scoring
        |
        v
 Recommendations
        |
        v
     MySQL Database
        |
        v
    JSON Response
        |
        v
   React Frontend
