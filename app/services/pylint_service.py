
import json
import subprocess
import sys


def analyze_python_code(file_path):
    """
    Analyze a Python file using Pylint.
    """

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pylint",
                "--output-format=json",
                file_path
            ],
            capture_output=True,
            text=True,
            timeout=60
        )

        try:
            issues = json.loads(result.stdout or "[]")
        except json.JSONDecodeError:
            issues = []

        return {
            "success": True,
            "file": file_path,
            "issues": issues,
            "issue_count": len(issues),
            "rating": (
                "Analysis completed"
                if result.returncode in (0, 1, 2, 4, 8, 16, 32)
                else "Analysis returned an unexpected status"
            ),
            "errors": result.stderr
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "message": "Pylint analysis timed out."
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }
