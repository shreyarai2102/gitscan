
import json
import subprocess
import tempfile
import shutil

from pathlib import Path

from backend.security.scanner_config import (
    SCANNER_TIMEOUT,
    MAX_FINDINGS,
    EXCLUDED_DIRECTORIES
)


CODEQL_EXE = Path(
    r"D:\tools\codeql-win64\codeql\codeql.exe"
)

PYTHON_QUERY_SUITE = (
    CODEQL_EXE.parent
    / "qlpacks"
    / "codeql"
    / "python-queries"
    / "1.9.0"
    / "codeql-suites"
    / "python-security-extended.qls"
)


def get_severity(rule_properties):
    """
    Convert CodeQL security-severity metadata
    into GitScan severity categories.
    """

    score = rule_properties.get("security-severity")

    try:
        score = float(score)
    except (TypeError, ValueError):
        return "UNKNOWN", None

    if score >= 9.0:
        severity = "CRITICAL"
    elif score >= 7.0:
        severity = "HIGH"
    elif score >= 4.0:
        severity = "MEDIUM"
    elif score > 0:
        severity = "LOW"
    else:
        severity = "UNKNOWN"

    return severity, score


def run_codeql_scan(repository_path: str) -> dict:
    """
    Perform Python static security analysis using CodeQL.

    Uses build-mode=none so repository code is not executed.
    Parses CodeQL SARIF output and normalizes findings.
    """

    repo_path = Path(repository_path).resolve()

    result = {
        "scanner": "CodeQL",
        "status": "failed",
        "total_findings": 0,
        "returned_findings": 0,
        "findings": []
    }

    if not repo_path.exists() or not repo_path.is_dir():
        result["message"] = "Repository directory does not exist."
        return result

    if not CODEQL_EXE.exists():
        result["message"] = "CodeQL executable was not found."
        return result

    if not PYTHON_QUERY_SUITE.exists():
        result["message"] = "CodeQL Python query suite was not found."
        return result

    excluded = {
        directory.lower()
        for directory in EXCLUDED_DIRECTORIES
    }

    python_files = [
        file_path
        for file_path in repo_path.rglob("*.py")
        if not any(
            part.lower() in excluded
            for part in file_path.relative_to(repo_path).parts
        )
    ]

    if not python_files:
        result["status"] = "not_applicable"
        result["message"] = "No eligible Python files found."
        return result

    try:
        with tempfile.TemporaryDirectory(
            prefix="gitscan_codeql_"
        ) as temp_directory:

            temp_path = Path(temp_directory)
            database_path = temp_path / "codeql_database"
            sarif_path = temp_path / "codeql_report.sarif"

            # Create CodeQL database without executing repository code.
            create_command = [
                str(CODEQL_EXE),
                "database",
                "create",
                str(database_path),
                "--language=python",
                f"--source-root={repo_path}",
                "--build-mode=none"
            ]

            create_result = subprocess.run(
                create_command,
                capture_output=True,
                text=True,
                timeout=SCANNER_TIMEOUT,
                shell=False,
                check=False
            )

            if create_result.returncode != 0:
                result["message"] = (
                    create_result.stderr.strip()
                    or "CodeQL database creation failed."
                )
                return result

            # Analyze the database and generate SARIF.
            analyze_command = [
                str(CODEQL_EXE),
                "database",
                "analyze",
                str(database_path),
                str(PYTHON_QUERY_SUITE),
                "--format=sarif-latest",
                f"--output={sarif_path}"
            ]

            analyze_result = subprocess.run(
                analyze_command,
                capture_output=True,
                text=True,
                timeout=SCANNER_TIMEOUT,
                shell=False,
                check=False
            )

            if analyze_result.returncode != 0:
                result["message"] = (
                    analyze_result.stderr.strip()
                    or "CodeQL analysis failed."
                )
                return result

            if not sarif_path.exists():
                result["message"] = "CodeQL SARIF report was not generated."
                return result

            with sarif_path.open(
                "r",
                encoding="utf-8"
            ) as report_file:
                report = json.load(report_file)

            findings = []

            for run in report.get("runs", []):

                driver = run.get("tool", {}).get(
                    "driver", {}
                )

                rules = {
                    rule.get("id"): rule
                    for rule in driver.get("rules", [])
                }

                for item in run.get("results", []):

                    rule_id = item.get("ruleId", "unknown")
                    rule = rules.get(rule_id, {})
                    properties = rule.get("properties", {})

                    severity, severity_score = get_severity(
                        properties
                    )

                    tags = properties.get("tags", [])

                    cwe_tags = [
                        tag.split("/")[-1]
                        for tag in tags
                        if "/cwe/" in tag.lower()
                    ]

                    locations = item.get("locations", [])

                    for location in locations:

                        physical = location.get(
                            "physicalLocation", {}
                        )

                        artifact = physical.get(
                            "artifactLocation", {}
                        )

                        region = physical.get("region", {})

                        findings.append({
                            "tool": "CodeQL",
                            "rule_id": rule_id,
                            "rule_name": properties.get("name"),
                            "severity": severity,
                            "severity_score": severity_score,
                            "confidence": (
                                properties.get("precision", "UNKNOWN")
                                .upper()
                            ),
                            "message": item.get(
                                "message", {}
                            ).get("text", "Security issue detected."),
                            "file": artifact.get("uri"),
                            "line": region.get("startLine"),
                            "cwe": cwe_tags,
                            "tags": tags,
                            "fingerprint": item.get(
                                "fingerprints", {}
                            )
                        })

            result["status"] = "completed"
            result["total_findings"] = len(findings)
            result["returned_findings"] = min(
                len(findings),
                MAX_FINDINGS
            )
            result["findings"] = findings[:MAX_FINDINGS]

            return result

    except subprocess.TimeoutExpired:
        result["message"] = "CodeQL scan timed out."
        return result

    except json.JSONDecodeError:
        result["message"] = "Invalid SARIF JSON returned by CodeQL."
        return result

    except Exception as error:
        result["message"] = str(error)
        return result
