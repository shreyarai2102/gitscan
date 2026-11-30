
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote

import requests

from backend.services import offline_mode
from backend.services.github_service import GITHUB_TOKEN

from backend.security.bandit_scanner import run_bandit_scan
from backend.security.pip_audit_scanner import run_pip_audit_scan
from backend.security.gitleaks_scanner import run_gitleaks_scan
from backend.security.codeql_scanner import run_codeql_scan
from backend.security.scanner_config import CODEQL_ENABLED
from backend.security.security_engine import analyze_security_results

# Repository download and extraction limits

MAX_ARCHIVE_SIZE = 50 * 1024 * 1024
MAX_EXTRACTED_SIZE = 200 * 1024 * 1024
MAX_ARCHIVE_FILES = 10000


def download_repository(owner, repository, branch, destination):
    """Download a GitHub repository ZIP archive."""

    url = (
        "https://api.github.com/repos/"
        f"{quote(owner, safe='')}/{quote(repository, safe='')}"
        f"/zipball/{quote(branch, safe='')}"
    )

    headers = {
        "Accept": "application/vnd.github+json"
    }

    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    total_size = 0

    with requests.get(
        url,
        headers=headers,
        stream=True,
        timeout=(10, 60)
    ) as response:

        response.raise_for_status()

        with open(destination, "wb") as archive:

            for chunk in response.iter_content(
                chunk_size=1024 * 1024
            ):
                if not chunk:
                    continue

                total_size += len(chunk)

                if total_size > MAX_ARCHIVE_SIZE:
                    raise ValueError(
                        "Repository archive exceeds the download size limit."
                    )

                archive.write(chunk)


def safely_extract_repository(archive_path, destination):
    """Safely extract a GitHub repository ZIP archive."""

    destination = Path(destination).resolve()

    total_size = 0
    file_count = 0

    with zipfile.ZipFile(archive_path, "r") as archive:

        members = archive.infolist()

        if len(members) > MAX_ARCHIVE_FILES:
            raise ValueError(
                "Repository archive contains too many files."
            )

        for member in members:

            member_path = PurePosixPath(member.filename)

            # Reject absolute paths and directory traversal.
            if member_path.is_absolute() or ".." in member_path.parts:
                raise ValueError(
                    "Unsafe path detected in repository archive."
                )

            if not member_path.parts:
                continue

            # GitHub ZIP archives contain one top-level directory.
            relative_path = Path(*member_path.parts[1:])

            if not relative_path.parts:
                continue

            # Skip symbolic links for safe repository extraction.
            file_mode = member.external_attr >> 16

            if (file_mode & 0o170000) == 0o120000:
                 continue

            target = (destination / relative_path).resolve()

            # Ensure extracted files remain inside destination.
            if not target.is_relative_to(destination):
                raise ValueError(
                    "Archive extraction attempted to leave its destination."
                )

            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue

            total_size += member.file_size
            file_count += 1

            if total_size > MAX_EXTRACTED_SIZE:
                raise ValueError(
                    "Extracted repository exceeds the size limit."
                )

            if file_count > MAX_ARCHIVE_FILES:
                raise ValueError(
                    "Repository contains too many files."
                )

            target.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with archive.open(member) as source:
                with open(target, "wb") as output:

                    extracted_size = 0

                    while True:
                        chunk = source.read(1024 * 1024)

                        if not chunk:
                            break

                        extracted_size += len(chunk)

                        if extracted_size > member.file_size:
                            raise ValueError(
                                "Archive file size does not match its metadata."
                            )

                        output.write(chunk)

                    if extracted_size != member.file_size:
                        raise ValueError(
                            "Incomplete file detected during extraction."
                        )

    return destination


def analyze_repository_security(repository_data, on_progress=None):
    """
    Download and scan public GitHub repositories.

    Private repositories are not downloaded or scanned.
    on_progress(stage, percent) is called between scanner steps.
    """

    def report(stage, percent):
        if on_progress:
            on_progress(stage, percent)

    scanner_functions = [
        ("Bandit", run_bandit_scan),
        ("Gitleaks", run_gitleaks_scan),
        ("pip-audit", run_pip_audit_scan),
        ("CodeQL", run_codeql_scan)
    ]

    # The slim image does not ship CodeQL. Omitting the scanner keeps
    # scan_status meaningful instead of permanently reporting "partial".
    if not CODEQL_ENABLED:
        scanner_functions = [
            (name, function)
            for name, function in scanner_functions
            if name != "CodeQL"
        ]

    license_present = bool(repository_data.get("license"))

    # Private repositories are not eligible for scanning.
    if repository_data.get("private", True):

        scanner_results = [
            {
                "scanner": scanner_name,
                "status": "not_applicable",
                "message": "Private repositories are not scanned.",
                "total_findings": 0,
                "findings": []
            }
            for scanner_name, _ in scanner_functions
        ]

        report("complete", 100)

        return analyze_security_results(
            scanner_results,
            license_present=license_present
        )

    # Get repository information from GitHub metadata.
    owner = repository_data["owner"]
    repository = repository_data["name"]
    default_branch = repository_data["default_branch"]

    # Offline demo mode uses pre-recorded scanner output instead of
    # downloading the repository archive.
    if offline_mode.should_use_fixtures(owner, repository):
        scanner_results = offline_mode.load_fixture(
            owner,
            repository,
            "security"
        )

        if scanner_results is None:
            scanner_results = [
                {
                    "scanner": scanner_name,
                    "status": "failed",
                    "message": "Offline demo security fixture is missing.",
                    "total_findings": 0,
                    "findings": []
                }
                for scanner_name, _ in scanner_functions
            ]

        report("complete", 100)

        return analyze_security_results(
            scanner_results,
            license_present=license_present
        )

    scanner_results = []

    try:

        with tempfile.TemporaryDirectory(
            prefix="gitscan_security_"
        ) as temporary_directory:

            temp_path = Path(temporary_directory)

            archive_path = temp_path / "repository.zip"
            source_path = temp_path / "source"

            source_path.mkdir()
            report("downloading", 10)

            # Download the public repository.
            download_repository(
                owner,
                repository,
                default_branch,
                archive_path
            )

            # Extract repository files safely.
            safely_extract_repository(
                archive_path,
                source_path
            )
            report("extracting", 20)

            # Execute the configured security scanners.
            for index, (scanner_name, scanner_function) in enumerate(
                scanner_functions
            ):
                report(scanner_name.lower(), 30 + index * 15)

                try:
                    scanner_result = scanner_function(
                        str(source_path)
                    )

                except Exception as error:

                    scanner_result = {
                        "scanner": scanner_name,
                        "status": "failed",
                        "message": str(error),
                        "total_findings": 0,
                        "findings": []
                    }

                scanner_results.append(scanner_result)

            report("scoring", 90)

    except Exception as error:

        # If downloading or extraction fails,
        # mark every scanner as failed.
        scanner_results = [
            {
                "scanner": scanner_name,
                "status": "failed",
                "message": str(error),
                "total_findings": 0,
                "findings": []
            }
            for scanner_name, _ in scanner_functions
        ]

    # Combine scanner findings and calculate security score.
    return analyze_security_results(
        scanner_results,
        license_present=license_present
    )
