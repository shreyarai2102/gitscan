def identify_strengths(analysis):

    strengths = []

    documentation = analysis.get("documentation", {})
    security = analysis.get("security", {})

    if documentation.get("readme_present"):
        strengths.append("Repository has a README file")

    if documentation.get("documentation_score", 0) >= 15:
        strengths.append("Repository has good documentation coverage")

    if security.get("license_present"):
        strengths.append("Repository has a license")

    return strengths
#Weak Area Detection
def identify_weak_areas(analysis):

    weak_areas = []

    documentation = analysis.get("documentation", {})
    security = analysis.get("security", {})

    if not documentation.get("readme_present"):
        weak_areas.append("README is missing")

    if documentation.get("documentation_score", 0) < 15:
        weak_areas.append("Documentation coverage can be improved")

    if not security.get("license_present"):
        weak_areas.append("Repository does not have a detected license")

    return weak_areas
#Recommendations from Actual Findings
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
#Documentation Recommendations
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
#Testing Recommendations
def generate_testing_recommendations(analysis):

    testing = analysis.get("testing", {})
    recommendations = []

    if not testing.get("testing_present", False):
        recommendations.append(
            "Add automated tests to improve repository reliability."
        )

    return recommendations
def generate_maintenance_recommendations(analysis):

    activity = analysis.get("activity", {})
    recommendations = []

    if activity.get("total_commits", 0) == 0:
        recommendations.append(
            "Repository has no commit activity. Check whether it is actively maintained."
        )

    return recommendations
def generate_collaboration_recommendations(analysis):

    contributors = analysis.get("contributors", {})
    recommendations = []

    if contributors.get("total_contributors", 0) <= 1:
        recommendations.append(
            "Repository has limited contributor participation."
        )

    return recommendations
def generate_security_recommendations(analysis):

    security = analysis.get("security", {})
    recommendations = []

    if not security.get("license_present"):
        recommendations.append(
            "Add an appropriate license to clarify repository usage and contribution terms."
        )

    return recommendations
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