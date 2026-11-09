
import re


# Normalize scanner file paths
def normalize_finding_path(file_path):

    if not file_path:
        return None

    path = str(file_path).replace("\\", "/")

    # Remove temporary scanner extraction directory.
    match = re.search(
        r"/gitscan_[^/]+/(.+)$",
        path,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    # Do not expose absolute machine paths in API recommendations.
    if re.match(r"^[A-Za-z]:/", path) or path.startswith("/"):
        return path.rsplit("/", 1)[-1]

    return path


# Format affected repository files
def format_file_summary(files):

    if not files:
        return "the affected repository files"

    unique_files = list(dict.fromkeys(files))

    summary = ", ".join(unique_files[:3])

    if len(unique_files) > 3:
        summary += f" and {len(unique_files) - 3} more files"

    return summary


# Identify Repository Strengths
def identify_strengths(analysis):

    strengths = []

    documentation = analysis.get("documentation", {})
    security = analysis.get("security", {})
    testing = analysis.get("testing", {})
    activity = analysis.get("activity", {})
    contributors = analysis.get("contributors", {})

    if documentation.get("readme_present"):
        strengths.append("Repository has a README file")

    if documentation.get("documentation_score", 0) >= 15:
        strengths.append("Repository has good documentation coverage")

    if security.get("license_present"):
        strengths.append("Repository has a license")

    if testing.get("testing_present", False):
        strengths.append("Repository includes automated tests")

    if activity.get("total_commits", 0) > 0:
        strengths.append("Repository has recorded commit activity")

    if contributors.get("total_contributors", 0) > 1:
        strengths.append("Repository has multiple contributors")

    if (
        security.get("score_status") == "available"
        and security.get("total_findings", 0) == 0
        and security.get("scan_status") == "completed"
    ):
        strengths.append(
            "No security findings were detected by the completed scanners"
        )

    return strengths


# Identify Repository Weak Areas
def identify_weak_areas(analysis):

    weak_areas = []

    documentation = analysis.get("documentation", {})
    security = analysis.get("security", {})
    testing = analysis.get("testing", {})
    activity = analysis.get("activity", {})
    contributors = analysis.get("contributors", {})

    if not documentation.get("readme_present"):
        weak_areas.append("README is missing")

    if documentation.get("documentation_score", 0) < 15:
        weak_areas.append("Documentation coverage can be improved")

    if not security.get("license_present"):
        weak_areas.append("Repository does not have a detected license")

    if not testing.get("testing_present", False):
        weak_areas.append("Automated testing is missing")

    if activity.get("total_commits", 0) == 0:
        weak_areas.append("No commit activity was detected")

    if contributors.get("total_contributors", 0) <= 1:
        weak_areas.append("Repository has limited contributor participation")

    if security.get("score_status") == "unavailable":
        weak_areas.append("Security assessment is unavailable")

    elif security.get("score_status") == "available":

        total = security.get("total_findings", 0)
        scopes = security.get("scope_counts", {})

        production_count = scopes.get(
            "production_or_other",
            security.get("scoring_findings", 0)
        )

        test_count = scopes.get(
            "test_or_fixture",
            security.get("excluded_test_fixture_findings", 0)
        )

        if total > 0:
            weak_areas.append(
                f"Security assessment detected {total} total findings: "
                f"{production_count} production/other and "
                f"{test_count} test/fixture findings. "
                f"{security.get('scoring_findings', production_count)} "
                "findings are considered for security scoring."
            )

    return weak_areas


# Generate General Recommendations
def generate_recommendations(analysis):

    recommendations = []

    documentation = analysis.get("documentation", {})
    security = analysis.get("security", {})

    if not documentation.get("readme_present"):
        recommendations.append(
            "Add a README file with project setup and usage instructions."
        )

    if documentation.get("documentation_score", 0) < 15:
        recommendations.append(
            "Improve project documentation and contribution guidelines."
        )

    if not security.get("license_present"):
        recommendations.append(
            "Consider adding an appropriate open-source license."
        )

    return recommendations


# Documentation Recommendations
def generate_documentation_recommendations(analysis):

    documentation = analysis.get("documentation", {})
    recommendations = []

    if not documentation.get("readme_present"):
        recommendations.append(
            "Add a README file explaining the project."
        )

    if documentation.get("documentation_score", 0) < 15:
        recommendations.append(
            "Add or improve supporting documentation."
        )

    return recommendations


# Testing Recommendations
def generate_testing_recommendations(analysis):

    testing = analysis.get("testing", {})
    recommendations = []

    if not testing.get("testing_present", False):
        recommendations.append(
            "Add automated tests to improve repository reliability."
        )

    return recommendations


# Maintenance Recommendations
def generate_maintenance_recommendations(analysis):

    activity = analysis.get("activity", {})
    recommendations = []

    if activity.get("total_commits", 0) == 0:
        recommendations.append(
            "Repository has no commit activity. Check whether it is actively maintained."
        )

    return recommendations


# Collaboration Recommendations
def generate_collaboration_recommendations(analysis):

    contributors = analysis.get("contributors", {})
    recommendations = []

    if contributors.get("total_contributors", 0) <= 1:
        recommendations.append(
            "Repository has limited contributor participation."
        )

    return recommendations


# Generate Specific Bandit Recommendations
def generate_bandit_recommendation(severity, rule_id, count, file_summary):

    if rule_id == "B101":
        return (
            f"Review Bandit {severity} finding B101 "
            f"({count} occurrence(s)) in {file_summary}. "
            "Replace assert statements with explicit conditional checks "
            "and appropriate exceptions wherever runtime validation "
            "must remain active under optimized Python."
        )

    if rule_id == "B113":
        return (
            f"Review Bandit {severity} finding B113 "
            f"({count} occurrence(s)) in {file_summary}. "
            "Add appropriate timeouts to HTTP requests to prevent "
            "indefinite waiting and resource exhaustion."
        )

    if rule_id in ("B301", "B403"):
        return (
            f"Review Bandit {severity} finding {rule_id} "
            f"({count} occurrence(s)) in {file_summary}. "
            "Avoid deserializing untrusted data with pickle. "
            "Use safer serialization formats where appropriate."
        )

    if rule_id == "B602":
        return (
            f"Review Bandit {severity} finding B602 "
            f"({count} occurrence(s)) in {file_summary}. "
            "Avoid shell execution with untrusted input. "
            "Prefer subprocess argument lists with shell=False "
            "and validate input."
        )

    return (
        f"Review Bandit {severity} finding {rule_id} "
        f"({count} occurrence(s)) in {file_summary}. "
        "Investigate the reported security issue and apply "
        "an appropriate secure coding fix."
    )


# Security Recommendations Based on Grouped Production Findings
def generate_security_recommendations(analysis):

    security = analysis.get("security", {})
    recommendations = []

    if not security.get("license_present"):
        recommendations.append(
            "Add an appropriate license to clarify repository usage "
            "and contribution terms."
        )

    if security.get("score_status") == "unavailable":
        recommendations.append(
            "Security assessment could not be completed. "
            "Check scanner availability and configuration, "
            "then run the scan again."
        )

    if security.get("scan_status") == "partial":
        recommendations.append(
            "Some security scanners could not complete. "
            "Review scanner errors and rerun the assessment."
        )

    findings = security.get("findings", [])

    # Test and fixture findings are retained in scan results,
    # but are not included in production remediation recommendations.
    production_findings = [
        finding
        for finding in findings
        if finding.get("scope") != "test_or_fixture"
    ]

    # Group similar production findings.
    grouped_findings = {}

    for finding in production_findings:

        tool = str(finding.get("tool", "")).lower()

        rule_id = finding.get("rule_id", "Unknown")

        if tool == "pip-audit":

            key = (
                tool,
                finding.get("package", "Unknown"),
                finding.get(
                    "vulnerability_id",
                    finding.get("vuln_id", rule_id)
                )
            )

        else:
            key = (tool, rule_id)

        if key not in grouped_findings:

            grouped_findings[key] = {
                "tool": tool,
                "rule_id": rule_id,
                "severity": str(
                    finding.get("severity", "UNKNOWN")
                ).upper(),
                "package": finding.get("package", "Unknown"),
                "version": finding.get("version", "Unknown"),
                "files": [],
                "count": 0
            }

        grouped_findings[key]["count"] += 1

        file_path = normalize_finding_path(
            finding.get("file")
        )

        if (
            file_path
            and file_path not in grouped_findings[key]["files"]
        ):
            grouped_findings[key]["files"].append(file_path)

    # Generate one recommendation for each finding group.
    for item in grouped_findings.values():

        tool = item["tool"]
        severity = item["severity"]
        rule_id = item["rule_id"]
        count = item["count"]
        files = item["files"]

        file_summary = format_file_summary(files)

        if tool == "bandit":

            recommendation = generate_bandit_recommendation(
                severity,
                rule_id,
                count,
                file_summary
            )

            recommendations.append(recommendation)

        elif tool == "gitleaks":

            recommendations.append(
                f"Review Gitleaks finding {rule_id} "
                f"({count} occurrence(s)) in {file_summary}. "
                "Verify whether credentials are exposed, revoke or rotate "
                "confirmed exposed credentials, and remove them from the code."
            )

        elif tool == "pip-audit":

            recommendations.append(
                f"Review vulnerable dependency {item['package']} "
                f"(installed version: {item['version']}). "
                "Check the reported vulnerability and upgrade to a patched "
                "version where available."
            )

        elif tool == "codeql":

            recommendations.append(
                f"Review CodeQL {severity} finding {rule_id} "
                f"({count} occurrence(s)) in {file_summary}. "
                "Investigate the affected code and apply an appropriate fix."
            )

    # Remove duplicate recommendations while preserving order.
    return list(dict.fromkeys(recommendations))


# Combine All Recommendations
def get_all_recommendations(analysis):

    return {
        "strengths": identify_strengths(analysis),

        "weak_areas": identify_weak_areas(analysis),

        "recommendations": generate_recommendations(analysis),

        "documentation": generate_documentation_recommendations(analysis),

        "testing": generate_testing_recommendations(analysis),

        "maintenance": generate_maintenance_recommendations(analysis),

        "collaboration": generate_collaboration_recommendations(analysis),

        "security": generate_security_recommendations(analysis)
    }
