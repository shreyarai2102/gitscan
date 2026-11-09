
from collections import Counter
from pathlib import PurePosixPath


# Security score deductions
SEVERITY_DEDUCTIONS = {
    "CRITICAL": 4.0,
    "HIGH": 2.0,
    "MEDIUM": 1.0,
    "LOW": 0.5,
    "UNKNOWN": 0.0
}


# Directories commonly containing tests, examples or fixtures
TEST_AND_FIXTURE_DIRECTORIES = {
    "test",
    "tests",
    "testing",
    "fixtures",
    "fixture",
    "examples",
    "example",
    "samples",
    "sample"
}


def classify_finding_scope(file_path):
    """
    Classify findings using their repository file paths.

    This classification provides context only.
    It does not prove that a finding is a false positive.
    """

    if not file_path:
        return "unknown"

    normalized_path = str(file_path).replace("\\", "/").lower()

    path_parts = PurePosixPath(normalized_path).parts

    if any(
        part in TEST_AND_FIXTURE_DIRECTORIES
        for part in path_parts
    ):
        return "test_or_fixture"

    filename = path_parts[-1] if path_parts else ""

    if (
        filename.startswith("test_")
        or filename.endswith("_test.py")
    ):
        return "test_or_fixture"

    return "production_or_other"


def analyze_security_results(scanner_results, license_present=False):
    """
    Combine findings from Bandit, pip-audit, Gitleaks and CodeQL.

    Calculate a security score out of 10.

    Test and fixture findings remain visible but are excluded
    from automatic score deductions.

    Unknown-scope findings remain included in score deductions
    to avoid treating unclassified findings as harmless.
    """

    findings = []
    scanner_statuses = []

    # Process scanner results
    for scanner_result in scanner_results:

        scanner_name = scanner_result.get(
            "scanner", "Unknown"
        )

        status = str(
            scanner_result.get("status", "failed")
        ).lower()

        scanner_statuses.append({
            "scanner": scanner_name,
            "status": status,
            "message": scanner_result.get("message")
        })

        for finding in scanner_result.get("findings", []):

            severity = str(
                finding.get("severity", "UNKNOWN")
            ).upper()

            if severity not in SEVERITY_DEDUCTIONS:
                severity = "UNKNOWN"

            normalized_finding = {
                **finding,
                "severity": severity,
                "scope": classify_finding_scope(
                    finding.get("file")
                )
            }

            findings.append(normalized_finding)

    # Count findings by severity
    severity_counts = Counter(
        finding["severity"]
        for finding in findings
    )

    # Count findings by scope
    scope_counts = Counter(
        finding["scope"]
        for finding in findings
    )

    # Separate findings used for scoring
    scoring_findings = [
        finding
        for finding in findings
        if finding["scope"] != "test_or_fixture"
    ]

    excluded_test_fixture_findings = [
        finding
        for finding in findings
        if finding["scope"] == "test_or_fixture"
    ]

    # Calculate deductions using only scoring findings
    total_deduction = sum(
        SEVERITY_DEDUCTIONS[finding["severity"]]
        for finding in scoring_findings
    )

    # Calculate scanner completion status
    completed_scanners = sum(
        scanner["status"] == "completed"
        for scanner in scanner_statuses
    )

    total_scanners = len(scanner_statuses)

    if completed_scanners == 0:

        security_score = 0.0
        score_status = "unavailable"

        if (
            total_scanners > 0
            and all(
                scanner["status"] == "not_applicable"
                for scanner in scanner_statuses
            )
        ):
            scan_status = "not_applicable"
        else:
            scan_status = "failed"

    else:

        security_score = max(
            0.0,
            round(10.0 - total_deduction, 2)
        )

        score_status = "available"

        if completed_scanners == total_scanners:
            scan_status = "completed"
        else:
            scan_status = "partial"

    return {
        "license_present": bool(license_present),

        # Security score
        "security_score": security_score,
        "score_status": score_status,
        "scan_status": scan_status,

        # Finding totals
        "total_findings": len(findings),

        "scoring_findings": len(scoring_findings),

        "excluded_test_fixture_findings": len(
            excluded_test_fixture_findings
        ),

        "total_deduction": round(total_deduction, 2),

        # Severity distribution across ALL findings
        "severity_counts": {
            "critical": severity_counts.get("CRITICAL", 0),
            "high": severity_counts.get("HIGH", 0),
            "medium": severity_counts.get("MEDIUM", 0),
            "low": severity_counts.get("LOW", 0),
            "unknown": severity_counts.get("UNKNOWN", 0)
        },

        # Scope distribution
        "scope_counts": {
            "production_or_other": scope_counts.get(
                "production_or_other", 0
            ),
            "test_or_fixture": scope_counts.get(
                "test_or_fixture", 0
            ),
            "unknown": scope_counts.get("unknown", 0)
        },

        # Scanner statuses
        "scanner_statuses": scanner_statuses,

        # Preserve ALL findings for review
        "findings": findings
    }
