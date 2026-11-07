
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from backend.security.scanner_config import (
    SCANNER_TIMEOUT,
    MAX_FINDINGS,
    EXCLUDED_DIRECTORIES,
)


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
    """Scan eligible repository files for exposed secrets."""

    repo_path = Path(repo_path).resolve()

    result = {
        "scanner": "gitleaks",
        "status": "failed",
        "total_findings": 0,
        "returned_findings": 0,
        "findings": [],
    }

    if not repo_path.exists() or not repo_path.is_dir():
        result["message"] = "Repository directory does not exist."
        return result

    if not GITLEAKS_EXE.exists():
        result["message"] = "Gitleaks executable was not found."
        return result

    try:
        excluded_paths = {
            directory.lower()
            for directory in EXCLUDED_DIRECTORIES
        }

        with tempfile.TemporaryDirectory(
            prefix="gitscan_gitleaks_"
        ) as temporary_directory:

            scan_root = Path(temporary_directory)

            copied_files = 0

            for file in repo_path.rglob("*"):

                relative_path = file.relative_to(repo_path)

                if any(
                    part.lower() in excluded_paths
                    for part in relative_path.parts
                ):
                    continue

                if file.is_symlink() or not file.is_file():
                    continue

                target = scan_root / relative_path

                target.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                shutil.copy2(file, target)
                copied_files += 1

            if copied_files == 0:
                result["status"] = "completed"
                result["message"] = "No eligible files found to scan."
                return result

            command = [
                str(GITLEAKS_EXE),
                "dir",
                "--no-banner",
                "--redact",
                "--report-format",
                "json",
                "--report-path",
                "-",
                str(scan_root),
            ]

            process = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=SCANNER_TIMEOUT,
                shell=False,
                check=False,
            )

            if process.returncode not in (0, 1):
                result["message"] = (
                    process.stderr.strip()
                    or f"Gitleaks exited with code {process.returncode}."
                )
                return result

            try:
                raw_findings = json.loads(
                    process.stdout or "[]"
                )
            except json.JSONDecodeError:
                result["message"] = "Gitleaks returned invalid JSON."
                return result

            normalized_findings = []
            seen = set()

            for finding in raw_findings:

                rule_id = finding.get("RuleID", "unknown")
                file_path = finding.get("File", "")
                line = finding.get("StartLine", 0)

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

            result["status"] = "completed"
            result["total_findings"] = len(normalized_findings)
            result["returned_findings"] = min(
                len(normalized_findings),
                MAX_FINDINGS
            )
            result["findings"] = normalized_findings[:MAX_FINDINGS]

            return result

    except subprocess.TimeoutExpired:
        result["message"] = "Gitleaks scan timed out."
        return result

    except Exception as error:
        result["message"] = str(error)
        return result
