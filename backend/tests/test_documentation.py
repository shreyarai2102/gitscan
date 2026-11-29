from backend.analysis.documentation import analyze_documentation


def test_documentation_analysis():
    files = [
        {"path": "README.md"},
        {"path": "CONTRIBUTING.md"},
        {"path": "docs/guide.md"}
    ]

    result = analyze_documentation(files)

    assert result["readme_present"] is True
    assert len(result["documentation_files"]) > 0
    assert result["documentation_score"] > 0


def test_empty_documentation():
    result = analyze_documentation([])

    assert result["readme_present"] is False
    assert result["documentation_score"] == 0