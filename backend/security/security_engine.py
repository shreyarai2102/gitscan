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

        scanner_name = scanner_result.get(
            "scanner", "Unknown"
        )

        status = scanner_result.get(
            "status", "failed"
        )

        scanner_statuses.append({
            "scanner": scanner_name,
            "status": status,
            "message": scanner_result.get("message")
        })

        findings.extend(
            scanner_result.get("findings", [])
        )

    # Count findings by severity.
    severity_counts = Counter(
        finding.get("severity", "UNKNOWN").upper()
        for finding in findings
    )

    # Calculate deductions.
    total_deduction = sum(
        SEVERITY_DEDUCTIONS.get(
            finding.get("severity", "UNKNOWN").upper(),
            0.0
        )
        for finding in findings
    )

    completed_scanners = sum(
        1 for scanner in scanner_statuses
        if scanner["status"] == "completed"
    )

    failed_scanners = sum(
        1 for scanner in scanner_statuses
        if scanner["status"] == "failed"
    )

    # A score is unavailable if no scanner completed.
    if completed_scanners == 0:
        security_score = 0.0
        score_status = "unavailable"
    else:
        security_score = max(
            0.0,
            round(10.0 - total_deduction, 2)
        )
        score_status = "available"

    # Report incomplete coverage separately.
    if completed_scanners == 0:
        scan_status = "failed"
    elif failed_scanners > 0:
        scan_status = "partial"
    else:
        scan_status = "completed"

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