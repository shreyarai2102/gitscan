def analyze_documentation(files):

    if not files:
        return {
            "readme_present": False,
            "documentation_files": [],
            "documentation_score": 0
        }

    file_names = [
        file.get("path", "").lower()
        for file in files
    ]

    readme_present = any(
        name == "readme.md"
        or name.startswith("readme.")
        for name in file_names
    )

    documentation_files = []

    documentation_names = [
        "contributing.md",
        "code_of_conduct.md",
        "changelog.md",
        "docs"
    ]

    for name in file_names:
        if any(doc_name in name for doc_name in documentation_names):
            documentation_files.append(name)

    score = 0

    if readme_present:
        score += 10

    if documentation_files:
        score += 5

    return {
        "readme_present": readme_present,
        "documentation_files": documentation_files,
        "documentation_score": score
    }