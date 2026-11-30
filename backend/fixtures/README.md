# Offline demo fixtures

GitScan can use these files when GitHub is unreachable. The data is
illustrative and is only shown when offline mode is enabled.

Each repository gets a directory named after its owner and repository:

```text
backend/fixtures/<owner>/<repository>/
├── repository.json      # GitHub /repos/{owner}/{repo} response
├── commits.json         # GitHub /repos/{owner}/{repo}/commits response
├── issues.json          # GitHub /repos/{owner}/{repo}/issues response
├── pull_requests.json   # GitHub /repos/{owner}/{repo}/pulls response
├── contributors.json    # GitHub /repos/{owner}/{repo}/contributors response
├── tree.json            # GitHub /repos/{owner}/{repo}/git/trees/{branch} response
└── security.json        # Pre-recorded scanner results
```

The directory names are case-insensitive. Add another repository by copying
this layout and filling in responses with the same shape as the GitHub REST API.

## Configuration

`GITHUB_OFFLINE_MODE` controls when fixtures are used:

| Value | Behaviour |
|---|---|
| `off` | Never use fixtures. |
| `auto` | Try GitHub first; use fixtures only when the connection fails. |
| `always` | Never call GitHub; always use fixtures. |

The local Docker Compose stack defaults to `auto`, so
`https://github.com/octocat/Hello-World` still produces a report without
internet. Set `GITHUB_OFFLINE_MODE=off` to restore the original
network-only behaviour.
