
import json
from datetime import datetime
from pathlib import Path


def generate_review_report(
    filename,
    pylint_result,
    bandit_result,
    radon_result,
    ai_result=None,
    quality_result=None
):
    """
    Generate a JSON code review report containing:
    Pylint, Bandit, Radon, AI Review and Code Quality Score.
    """

    try:
        # Create reports directory
        report_folder = (
            Path(__file__).resolve().parent.parent.parent / "reports"
        )
        report_folder.mkdir(parents=True, exist_ok=True)

        # Prepare report data
        report_data = {
            "filename": filename,

            "generated_at": datetime.now().isoformat(
                timespec="seconds"
            ),

            "pylint_analysis": pylint_result,

            "bandit_analysis": bandit_result,

            "radon_analysis": radon_result,

            "ai_review": ai_result or {
                "success": False,
                "status": "unavailable",
                "message": "AI review was not available."
            },

            "quality_score": quality_result or {
                "score": 0,
                "grade": "Unavailable",
                "message": "Quality score was not calculated."
            }
        }

        # Generate unique report filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        safe_filename = Path(filename).name.replace(".", "_")

        report_filename = (
            f"{safe_filename}_{timestamp}.json"
        )

        report_path = report_folder / report_filename

        # Save JSON report
        with open(
            report_path,
            "w",
            encoding="utf-8"
        ) as report_file:

            json.dump(
                report_data,
                report_file,
                indent=4,
                ensure_ascii=False
            )

        return {
            "success": True,
            "message": "Code review report generated successfully.",
            "report_filename": report_filename,
            "report_path": str(report_path)
        }

    except (OSError, TypeError, ValueError) as error:

        return {
            "success": False,
            "message": f"Report generation failed: {error}"
        }

