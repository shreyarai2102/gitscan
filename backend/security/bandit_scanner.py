
import json
import subprocess
import sys

from pathlib import Path

from backend.security.scanner_config import (
    SCANNER_TIMEOUT,
    MAX_FINDINGS,
    EXCLUDED_DIRECTORIES
)
from backend.security.subprocess_env import scanner_environment


def run_bandit_scan(repository_path: str) -> dict:
    """
    Perform static security analysis of Python files
    using the Bandit security scanner.
    """

    repo_path = Path(repository_path).resolve()

    if not repo_path.exists() or not repo_path.is_dir():
        return {
            "scanner": "Bandit",
            "status": "failed",
            "message": "Repository directory does not exist.",
            "total_findings": 0,
            "findings": []
        }

    # Check for Python files outside excluded directories
    python_files = [
        path for path in repo_path.rglob("*.py")
        if not any(
            part in EXCLUDED_DIRECTORIES
            for part in path.relative_to(repo_path).parts
        )
    ]

    if not python_files:
        return {
            "scanner": "Bandit",
            "status": "not_applicable",
            "message": "No Python files found outside excluded directories.",
            "total_findings": 0,
            "findings": []
        }

    # Exclude virtual environments and generated directories
    excluded_paths = [
        str(repo_path / directory)
        for directory in EXCLUDED_DIRECTORIES
    ]

    command = [
        sys.executable,
        "-m",
        "bandit",
        "-r",
        str(repo_path),
        "-f",
        "json",
        "-q",
        "-x",
        ",".join(excluded_paths)
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=SCANNER_TIMEOUT,
            shell=False,
            check=False,
            env=scanner_environment()
        )

        # Bandit exit code 1 means findings were detected.
        if result.returncode not in (0, 1):
            return {
                "scanner": "Bandit",
                "status": "failed",
                "message": result.stderr.strip()
                or "Bandit execution failed.",
                "total_findings": 0,
                "findings": []
            }

        report = json.loads(result.stdout or "{}")
        raw_findings = report.get("results", [])

        findings = []

        for item in raw_findings[:MAX_FINDINGS]:

            # Convert absolute paths into repository-relative paths
            finding_path = Path(item.get("filename", ""))

            if finding_path.is_absolute():
                try:
                    finding_path = finding_path.resolve().relative_to(repo_path)
                except ValueError:
                    finding_path = Path(item.get("filename", ""))

            findings.append({
                "tool": "Bandit",
                "rule_id": item.get("test_id"),
                "severity": item.get("issue_severity"),
                "confidence": item.get("issue_confidence"),
                "message": item.get("issue_text"),
                "file": finding_path.as_posix(),
                "line": item.get("line_number"),
                "cwe": item.get("issue_cwe", {}).get("id")
            })

        return {
            "scanner": "Bandit",
            "status": "completed",
            "total_findings": len(raw_findings),
            "returned_findings": len(findings),
            "findings": findings
        }

    except subprocess.TimeoutExpired:
        return {
            "scanner": "Bandit",
            "status": "failed",
            "message": "Bandit scan timed out.",
            "total_findings": 0,
            "findings": []
        }

    except json.JSONDecodeError:
        return {
            "scanner": "Bandit",
            "status": "failed",
            "message": "Invalid JSON returned by Bandit.",
            "total_findings": 0,
            "findings": []
        }

    except Exception as error:
        return {
            "scanner": "Bandit",
            "status": "failed",
            "message": str(error),
            "total_findings": 0,
            "findings": []
        }
