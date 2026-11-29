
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


def run_pip_audit_scan(repository_path: str) -> dict:
    """
    Scan Python requirements files for known vulnerabilities
    using pip-audit.
    """

    repo_path = Path(repository_path).resolve()

    if not repo_path.exists() or not repo_path.is_dir():
        return {
            "scanner": "pip-audit",
            "status": "failed",
            "message": "Repository directory does not exist.",
            "total_findings": 0,
            "findings": []
        }

    # Find requirements.txt files while excluding generated directories.
    dependency_files = []

    for file_path in repo_path.rglob("requirements.txt"):
        relative_parts = file_path.relative_to(repo_path).parts

        if any(part in EXCLUDED_DIRECTORIES for part in relative_parts):
            continue

        dependency_files.append(file_path)

    if not dependency_files:
        return {
            "scanner": "pip-audit",
            "status": "not_applicable",
            "message": "No requirements.txt files found.",
            "total_findings": 0,
            "findings": []
        }

    findings = []
    seen_findings = set()
    errors = []

    for dependency_file in dependency_files:

        command = [
            sys.executable,
            "-m",
            "pip_audit",
            "-r",
            str(dependency_file),
            "--format",
            "json",
            "--progress-spinner",
            "off"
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

            # Exit code 1 can indicate detected vulnerabilities.
            if result.returncode not in (0, 1):
                errors.append(
                    result.stderr.strip()
                    or f"pip-audit failed for {dependency_file.name}"
                )
                continue

            report = json.loads(result.stdout or "{}")

            dependencies = report.get("dependencies", [])

            for dependency in dependencies:

                package_name = dependency.get("name")
                package_version = dependency.get("version")

                for vulnerability in dependency.get("vulns", []):

                    vulnerability_id = vulnerability.get("id")

                    # Avoid duplicate vulnerability records.
                    finding_key = (
                        package_name,
                        package_version,
                        vulnerability_id
                    )

                    if finding_key in seen_findings:
                        continue

                    seen_findings.add(finding_key)

                    fix_versions = vulnerability.get(
                        "fix_versions", []
                    )

                    findings.append({
                        "tool": "pip-audit",
                        "rule_id": vulnerability_id,
                        "severity": "UNKNOWN",
                        "confidence": "HIGH",
                        "message": (
                            vulnerability.get("description")
                            or "Known dependency vulnerability."
                        ),
                        "package": package_name,
                        "installed_version": package_version,
                        "fixed_version": (
                            fix_versions[0] if fix_versions else None
                        ),
                        "fix_versions": fix_versions,
                        "file": str(dependency_file),
                        "aliases": vulnerability.get("aliases", [])
                    })

        except subprocess.TimeoutExpired:
            errors.append(
                f"pip-audit timed out for {dependency_file.name}"
            )

        except json.JSONDecodeError:
            errors.append(
                f"Invalid JSON returned for {dependency_file.name}"
            )

        except Exception as error:
            errors.append(str(error))

    if errors:
        return {
            "scanner": "pip-audit",
            "status": "failed",
            "message": "; ".join(errors),
            "total_findings": len(findings),
            "returned_findings": min(len(findings), MAX_FINDINGS),
            "findings": findings[:MAX_FINDINGS]
        }

    return {
        "scanner": "pip-audit",
        "status": "completed",
        "total_findings": len(findings),
        "returned_findings": min(len(findings), MAX_FINDINGS),
        "findings": findings[:MAX_FINDINGS]
    }
