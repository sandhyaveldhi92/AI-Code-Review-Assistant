
import json
import subprocess
import sys


def analyze_security(file_path):
    """
    Analyze Python code for security issues using Bandit.
    """

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "bandit",
                "-f",
                "json",
                file_path
            ],
            capture_output=True,
            text=True,
            timeout=60
        )

        try:
            report = json.loads(result.stdout or "{}")
        except json.JSONDecodeError:
            report = {}

        results = report.get("results", [])

        return {
            "success": True,
            "file": file_path,
            "issues": results,
            "issue_count": len(results),
            "metrics": report.get("metrics", {}),
            "errors": result.stderr
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "message": "Bandit security analysis timed out."
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }
