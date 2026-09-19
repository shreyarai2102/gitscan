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

    for name in file_names:

        file_name = name.split("/")[-1]
        file_name_without_extension = file_name.rsplit(".", 1)[0]

        is_test_file = (
            file_name.startswith("test_")
            or file_name.startswith("test.")
            or file_name_without_extension.endswith("_test")
            or ".spec." in file_name
            or name.startswith("tests/")
            or "/tests/" in f"/{name}/"
            or "__tests__/" in name
        )

        if is_test_file:
            test_files.append(name)

    testing_present = len(test_files) > 0

    testing_score = 10 if testing_present else 0

    return {
        "testing_present": testing_present,
        "test_files": test_files,
        "testing_score": testing_score
    }