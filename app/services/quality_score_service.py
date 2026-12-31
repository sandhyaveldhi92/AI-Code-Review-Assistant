
def calculate_quality_score(pylint_result, bandit_result, radon_result):
    """
    Calculate a code quality score out of 100.
    Uses Pylint, Bandit and Radon analysis results.
    """

    score = 100
    deductions = {
        "pylint": 0,
        "security": 0,
        "complexity": 0
    }

    # 1. Pylint deductions
    for issue in pylint_result.get("issues", []):
        issue_type = issue.get("type", "").lower()

        if issue_type == "fatal":
            deductions["pylint"] += 10
        elif issue_type == "error":
            deductions["pylint"] += 5
        elif issue_type == "warning":
            deductions["pylint"] += 2
        elif issue_type == "refactor":
            deductions["pylint"] += 1
        elif issue_type == "convention":
            deductions["pylint"] += 0.5

    # 2. Bandit security deductions
    for issue in bandit_result.get("issues", []):
        severity = issue.get("issue_severity", "").upper()

        if severity == "HIGH":
            deductions["security"] += 10
        elif severity == "MEDIUM":
            deductions["security"] += 5
        elif severity == "LOW":
            deductions["security"] += 2

    # 3. Radon complexity deductions
    def collect_complexities(value):
        complexities = []

        if isinstance(value, dict):
            if isinstance(value.get("complexity"), (int, float)):
                complexities.append(value["complexity"])

            for child in value.values():
                if isinstance(child, (dict, list)):
                    complexities.extend(collect_complexities(child))

        elif isinstance(value, list):
            for child in value:
                complexities.extend(collect_complexities(child))

        return complexities

    cc_data = radon_result.get("cyclomatic_complexity", {})
    complexities = collect_complexities(cc_data)

    for complexity in complexities:
        if complexity > 30:
            deductions["complexity"] += 15
        elif complexity > 20:
            deductions["complexity"] += 10
        elif complexity > 10:
            deductions["complexity"] += 5
        elif complexity > 5:
            deductions["complexity"] += 2

    # Maintainability Index deductions
    def collect_mi_values(value):
        values = []

        if isinstance(value, dict):
            if isinstance(value.get("mi"), (int, float)):
                values.append(value["mi"])

            for child in value.values():
                if isinstance(child, (dict, list)):
                    values.extend(collect_mi_values(child))

        elif isinstance(value, list):
            for child in value:
                values.extend(collect_mi_values(child))

        elif isinstance(value, (int, float)):
            values.append(value)

        return values

    mi_data = radon_result.get("maintainability_index", {})
    mi_values = collect_mi_values(mi_data)

    if mi_values:
        average_mi = sum(mi_values) / len(mi_values)

        if average_mi < 10:
            deductions["complexity"] += 20
        elif average_mi < 20:
            deductions["complexity"] += 15
        elif average_mi < 40:
            deductions["complexity"] += 10
        elif average_mi < 60:
            deductions["complexity"] += 5

    # Calculate final score
    total_deduction = sum(deductions.values())
    score = max(0, min(100, round(score - total_deduction)))

    # Assign quality grade
    if score >= 90:
        grade = "Excellent"
    elif score >= 75:
        grade = "Good"
    elif score >= 60:
        grade = "Average"
    elif score >= 40:
        grade = "Poor"
    else:
        grade = "Critical"

    return {
        "score": score,
        "grade": grade,
        "deductions": deductions,
        "total_deduction": total_deduction
    }
