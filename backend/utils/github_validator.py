from urllib.parse import urlparse
def extract_repo_details(repo_url: str):

    parsed_url = urlparse(repo_url)

    if parsed_url.scheme != "https":
        raise ValueError("URL must use HTTPS")

    if parsed_url.netloc.lower() != "github.com":
        raise ValueError("URL must be a GitHub URL")

    path_parts = parsed_url.path.strip("/").split("/")

    if len(path_parts) != 2:
        raise ValueError("Invalid GitHub repository URL")

    owner = path_parts[0]
    repository = path_parts[1]

    if not owner or not repository:
        raise ValueError("Owner and repository are required")

    return owner, repository