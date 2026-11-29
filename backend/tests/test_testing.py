from backend.analysis.testing import analyze_testing


def test_testing_analysis():
    files = [
        {"path": "tests/test_main.py"},
        {"path": "README.md"}
    ]

    result = analyze_testing(files)

    assert result["testing_present"] is True
    assert len(result["test_files"]) > 0
    assert result["testing_score"] == 10


def test_empty_testing():
    result = analyze_testing([])

    assert result["testing_present"] is False
    assert result["testing_score"] == 0