
import json
import subprocess
import sys


def analyze_complexity(file_path):
    """
    Analyze Python code complexity using Radon.
    """

    try:
        # Cyclomatic Complexity
        cc_result = subprocess.run(
            [
                sys.executable,
                "-m",
                "radon",
                "cc",
                file_path,
                "-j"
            ],
            capture_output=True,
            text=True,
            timeout=60
        )

        # Maintainability Index
        mi_result = subprocess.run(
            [
                sys.executable,
                "-m",
                "radon",
                "mi",
                file_path,
                "-j"
            ],
            capture_output=True,
            text=True,
            timeout=60
        )

        if cc_result.returncode != 0 or mi_result.returncode != 0:
            return {
                "success": False,
                "message": cc_result.stderr or mi_result.stderr
            }

        cc_data = json.loads(cc_result.stdout or "{}")
        mi_data = json.loads(mi_result.stdout or "{}")

        return {
            "success": True,
            "file": file_path,
            "cyclomatic_complexity": cc_data,
            "maintainability_index": mi_data
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "message": "Radon analysis timed out."
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }
