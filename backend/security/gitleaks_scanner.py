
import json
import subprocess
from pathlib import Path

from security.scanner_config import (
    SCANNER_TIMEOUT,
    MAX_FINDINGS,
    EXCLUDED_DIRECTORIES,
)


# Gitleaks executable installed through Windows Winget
GITLEAKS_EXE = (
    Path.home()
    / "AppData"
    / "Local"
    / "Microsoft"
    / "WinGet"
    / "Packages"
    / "Gitleaks.Gitleaks_Microsoft.Winget.Source_8wekyb3d8bbwe"
    / "gitleaks.exe"
)


def run_gitleaks_scan(repo_path):
    """
    Scan repository files for exposed secrets using Gitleaks.

    Repository code is never executed.
    Detected secret values are redacted from the report.
    """

    repo_path = Path(repo_path).resolve()

    result = {
        "scanner": "gitleaks",
        "status": "failed",
        "total_findings": 0,
        "returned_findings": 0,
        "findings": [],
    }

    # Validate repository directory
    if not repo_path.exists() or not repo_path.is_dir():
        result["message"] = "Repository directory does not exist."
        return result

    # Validate Gitleaks executable
    if not GITLEAKS_EXE.exists():
        result["message"] = "Gitleaks executable was not found."
        return result

    try:
        # Excluded directories
        excluded_paths = {
            directory.lower()
            for directory in EXCLUDED_DIRECTORIES
        }

        # Collect files while excluding unwanted directories
        scan_files = [
            str(file)
            for file in repo_path.rglob("*")
            if file.is_file()
            and not any(
                part.lower() in excluded_paths
                for part in file.relative_to(repo_path).parts
            )
        ]

        if not scan_files:
            result["status"] = "completed"
            result["message"] = "No eligible files found to scan."
            return result

        # Gitleaks command
        command = [
            str(GITLEAKS_EXE),
            "dir",
            "--no-banner",
            "--redact",
            "--report-format",
            "json",
            "--report-path",
            "-",
            *scan_files,
        ]

        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=SCANNER_TIMEOUT,
            shell=False,
            check=False,
        )

        # Exit code 1 means leaks were detected
        if process.returncode not in (0, 1):
            result["message"] = (
                process.stderr.strip()
                or f"Gitleaks exited with code {process.returncode}."
            )
            return result

        # Parse JSON output
        try:
            raw_findings = json.loads(
                process.stdout or "[]"
            )
        except json.JSONDecodeError:
            result["message"] = (
                "Gitleaks returned invalid JSON."
            )
            return result

        normalized_findings = []
        seen = set()

        for finding in raw_findings:

            rule_id = finding.get("RuleID", "unknown")
            file_path = finding.get("File", "")
            line = finding.get("StartLine", 0)

            # Avoid duplicate findings
            fingerprint = (
                rule_id,
                file_path,
                line,
            )

            if fingerprint in seen:
                continue

            seen.add(fingerprint)

            normalized_findings.append({
                "tool": "gitleaks",
                "rule_id": rule_id,
                "severity": "HIGH",
                "confidence": "HIGH",
                "message": finding.get(
                    "Description",
                    "Potential exposed secret detected."
                ),
                "file": file_path,
                "line": line,
                "secret": "REDACTED",
                "fingerprint": finding.get("Fingerprint"),
            })

        # Final result
        result["status"] = "completed"

        result["total_findings"] = len(
            normalized_findings
        )

        result["returned_findings"] = min(
            len(normalized_findings),
            MAX_FINDINGS
        )

        result["findings"] = normalized_findings[
            :MAX_FINDINGS
        ]

        return result

    except subprocess.TimeoutExpired:
        result["message"] = "Gitleaks scan timed out."
        return result

    except Exception as error:
        result["message"] = str(error)
        return result
