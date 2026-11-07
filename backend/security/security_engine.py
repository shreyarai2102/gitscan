
from collections import Counter


SEVERITY_DEDUCTIONS = {
    "CRITICAL": 4.0,
    "HIGH": 2.0,
    "MEDIUM": 1.0,
    "LOW": 0.5,
    "UNKNOWN": 0.0
}


def analyze_security_results(scanner_results, license_present=False):
    """
    Combine findings from Bandit, pip-audit, Gitleaks and CodeQL.
    Calculate a security score out of 10.
    """

    findings = []
    scanner_statuses = []

    for scanner_result in scanner_results:

        scanner_name = scanner_result.get("scanner", "Unknown")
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
                "severity": severity
            }

            findings.append(normalized_finding)

    severity_counts = Counter(
        finding["severity"] for finding in findings
    )

    total_deduction = sum(
        SEVERITY_DEDUCTIONS[finding["severity"]]
        for finding in findings
    )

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
        "security_score": security_score,
        "score_status": score_status,
        "scan_status": scan_status,
        "total_findings": len(findings),

        "severity_counts": {
            "critical": severity_counts.get("CRITICAL", 0),
            "high": severity_counts.get("HIGH", 0),
            "medium": severity_counts.get("MEDIUM", 0),
            "low": severity_counts.get("LOW", 0),
            "unknown": severity_counts.get("UNKNOWN", 0)
        },

        "scanner_statuses": scanner_statuses,
        "findings": findings
    }
