def analyze_testing(files):

    if not files:
        return {
            "testing_present": False,
            "test_files": [],
            "testing_score": 0
        }

    file_names = [
        file.get("path", "").lower()
        for file in files
    ]

    test_files = []

    test_keywords = [
        "test",
        "tests",
        "pytest",
        "unittest",
        "jest",
        "spec"
    ]

    for name in file_names:

        if any(keyword in name for keyword in test_keywords):
            test_files.append(name)

    testing_present = len(test_files) > 0

    testing_score = 10 if testing_present else 0

    return {
        "testing_present": testing_present,
        "test_files": test_files,
        "testing_score": testing_score
    }