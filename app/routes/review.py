
import os
import json

from flask import (
    Blueprint,
    jsonify,
    send_from_directory,
    render_template
)

from flask_jwt_extended import jwt_required, get_jwt_identity

from app import db
from app.models.review import Review

from app.services.report_service import generate_review_report
from app.services.pylint_service import analyze_python_code
from app.services.bandit_service import analyze_security
from app.services.radon_service import analyze_complexity
from app.services.ai_review_service import review_python_code
from app.services.quality_score_service import calculate_quality_score


review_bp = Blueprint("review", __name__)


# --------------------------------------------------
# Get uploaded Python file path
# --------------------------------------------------

def get_uploaded_file_path(filename):
    """Validate and return the path of an uploaded Python file."""

    upload_folder = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "..",
            "uploads"
        )
    )

    file_path = os.path.abspath(
        os.path.join(upload_folder, filename)
    )

    if os.path.commonpath([upload_folder, file_path]) != upload_folder:
        return None

    if not filename.lower().endswith(".py"):
        return None

    if not os.path.isfile(file_path):
        return None

    return file_path


# --------------------------------------------------
# Generate code quality recommendations
# --------------------------------------------------

def generate_code_recommendations(report_data):
    """Generate practical recommendations from analysis results."""

    recommendations = []

    # Pylint recommendations
    pylint_data = report_data.get("pylint_analysis", {})
    pylint_issues = pylint_data.get("issues", [])

    for issue in pylint_issues[:8]:

        message = issue.get(
            "message",
            "Code quality issue detected."
        )

        line = issue.get("line")
        symbol = issue.get("symbol", "")

        recommendation = f"Pylint: {message}"

        if symbol:
            recommendation += f" (Issue: {symbol})"

        if line:
            recommendation += f" - Line {line}"

        recommendations.append(recommendation)

    # Bandit security recommendations
    bandit_data = report_data.get("bandit_analysis", {})
    bandit_issues = bandit_data.get("issues", [])

    for issue in bandit_issues[:8]:

        message = (
            issue.get("issue_text")
            or issue.get("message")
            or "Potential security issue detected."
        )

        severity = issue.get("issue_severity", "Unknown")
        line = issue.get("line_number")

        recommendation = f"Security ({severity}): {message}"

        if line:
            recommendation += f" - Line {line}"

        recommendations.append(recommendation)

    # Radon cyclomatic complexity recommendations
    radon_data = report_data.get("radon_analysis", {})

    complexity_data = radon_data.get(
        "cyclomatic_complexity",
        {}
    )

    for file_results in complexity_data.values():

        if not isinstance(file_results, list):
            continue

        for item in file_results:

            complexity = item.get("complexity", 0)
            name = item.get("name", "Unknown function")
            rank = item.get("rank", "Unknown")

            if complexity >= 10:

                recommendations.append(
                    f"High complexity in '{name}' "
                    f"(complexity {complexity}, rank {rank}). "
                    "Break this function into smaller functions "
                    "and simplify its conditions."
                )

            elif complexity >= 6:

                recommendations.append(
                    f"Consider simplifying '{name}' "
                    f"(complexity {complexity}, rank {rank}). "
                    "Reduce nested conditions and repeated logic."
                )

    # Radon maintainability recommendations
    maintainability_data = radon_data.get(
        "maintainability_index",
        {}
    )

    for file_result in maintainability_data.values():

        if not isinstance(file_result, dict):
            continue

        maintainability = file_result.get("mi")

        if isinstance(maintainability, (int, float)):

            if maintainability < 40:

                recommendations.append(
                    "Very low maintainability index. "
                    "Refactor complex functions, reduce duplication "
                    "and improve code documentation."
                )

            elif maintainability < 65:

                recommendations.append(
                    "Maintainability can be improved. "
                    "Simplify complex code and improve documentation."
                )

    # Remove duplicate recommendations
    recommendations = list(dict.fromkeys(recommendations))

    if not recommendations:

        recommendations.append(
            "Great work! No major issues were detected by the "
            "available static analysis checks. Continue following "
            "Python coding and security best practices."
        )

    return recommendations


# --------------------------------------------------
# Generate code review report
# --------------------------------------------------

@review_bp.route(
    "/review/report/<filename>",
    methods=["POST"]
)
@jwt_required()
def generate_report(filename):

    file_path = get_uploaded_file_path(filename)

    if file_path is None:

        return jsonify({
            "success": False,
            "message": "Invalid or missing Python file."
        }), 404

    # Run Pylint analysis
    pylint_result = analyze_python_code(file_path)

    # Run Bandit security analysis
    bandit_result = analyze_security(file_path)

    # Run Radon complexity analysis
    radon_result = analyze_complexity(file_path)

    if not all([
        pylint_result.get("success"),
        bandit_result.get("success"),
        radon_result.get("success")
    ]):

        return jsonify({
            "success": False,
            "message": "One or more code analyses failed."
        }), 500

    # Run AI code review
    ai_result = review_python_code(file_path)

    # Calculate code quality score
    quality_result = calculate_quality_score(
        pylint_result,
        bandit_result,
        radon_result
    )

    # Generate combined JSON report
    result = generate_review_report(
        filename=filename,
        pylint_result=pylint_result,
        bandit_result=bandit_result,
        radon_result=radon_result,
        ai_result=ai_result,
        quality_result=quality_result
    )

    if not result["success"]:
        return jsonify(result), 500

    # Save review history for logged-in user
    try:

        current_user_id = int(get_jwt_identity())

        review = Review(
            user_id=current_user_id,
            filename=filename,
            report_filename=result["report_filename"],
            status="completed"
        )

        db.session.add(review)
        db.session.commit()

    except Exception as error:

        db.session.rollback()

        print("REVIEW HISTORY ERROR:", str(error))

        return jsonify({
            "success": False,
            "message": (
                "Report generated, but saving review history failed."
            )
        }), 500

    return jsonify({
        "success": True,
        "message": result["message"],
        "report_filename": result["report_filename"],
        "ai_review_success": ai_result.get("success", False),
        "quality_score": quality_result
    }), 200


# --------------------------------------------------
# Get review history, quality scores and recommendations
# --------------------------------------------------

@review_bp.route(
    "/review/history",
    methods=["GET"]
)
@jwt_required()
def get_review_history():

    current_user_id = int(get_jwt_identity())

    reviews = (
        Review.query
        .filter_by(user_id=current_user_id)
        .order_by(Review.created_at.desc())
        .all()
    )

    history = []

    report_folder = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "..",
            "reports"
        )
    )

    for review in reviews:

        quality_score = None
        recommendations = []

        report_path = os.path.join(
            report_folder,
            review.report_filename
        )

        if os.path.isfile(report_path):

            try:

                with open(
                    report_path,
                    "r",
                    encoding="utf-8"
                ) as report_file:

                    report_data = json.load(report_file)

                quality_score = report_data.get("quality_score")

                recommendations = generate_code_recommendations(
                    report_data
                )

            except (OSError, json.JSONDecodeError) as error:

                print("REPORT READ ERROR:", str(error))

        history.append({
            "id": review.id,
            "filename": review.filename,
            "report_filename": review.report_filename,
            "status": review.status,
            "created_at": review.created_at.isoformat(),
            "quality_score": quality_score,
            "recommendations": recommendations
        })

    return jsonify({
        "success": True,
        "total_reviews": len(history),
        "history": history,
        "reviews": history
    }), 200


# --------------------------------------------------
# Verify report ownership
# --------------------------------------------------

def get_user_report(report_filename):

    if not report_filename.endswith(".json"):
        return None

    current_user_id = int(get_jwt_identity())

    return Review.query.filter_by(
        user_id=current_user_id,
        report_filename=report_filename
    ).first()


# --------------------------------------------------
# View JSON report
# --------------------------------------------------

@review_bp.route(
    "/review/report/view/<report_filename>",
    methods=["GET"]
)
@jwt_required()
def view_report(report_filename):

    review = get_user_report(report_filename)

    if review is None:

        return jsonify({
            "success": False,
            "message": "Report not found."
        }), 404

    report_folder = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "..",
            "reports"
        )
    )

    return send_from_directory(
        report_folder,
        review.report_filename,
        mimetype="application/json",
        as_attachment=False
    )


# --------------------------------------------------
# Download JSON report
# --------------------------------------------------

@review_bp.route(
    "/review/report/download/<report_filename>",
    methods=["GET"]
)
@jwt_required()
def download_report(report_filename):

    review = get_user_report(report_filename)

    if review is None:

        return jsonify({
            "success": False,
            "message": "Report not found."
        }), 404

    report_folder = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "..",
            "reports"
        )
    )

    return send_from_directory(
        report_folder,
        review.report_filename,
        mimetype="application/json",
        as_attachment=True,
        download_name=review.report_filename
    )


# --------------------------------------------------
# Display detailed HTML report page
# --------------------------------------------------

@review_bp.route(
    "/review/report/page/<report_filename>",
    methods=["GET"]
)
@jwt_required()
def report_page(report_filename):

    review = get_user_report(report_filename)

    if review is None:

        return jsonify({
            "success": False,
            "message": "Report not found."
        }), 404

    return render_template(
        "report.html",
        report_filename=review.report_filename
    )
