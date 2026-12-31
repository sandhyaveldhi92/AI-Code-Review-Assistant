
from flask import Blueprint, jsonify, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from app.models.review import Review


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "success",
        "message": "Welcome to AI Code Review Assistant!",
        "application": "Python AI Code Review Assistant"
    }), 200


@dashboard_bp.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "message": "AI Code Review Assistant backend is running."
    }), 200


@dashboard_bp.route("/dashboard", methods=["GET"])
def dashboard():
    return render_template("dashboard.html")


@dashboard_bp.route("/upload", methods=["GET"])
def upload_page():
    return render_template("upload.html")


@dashboard_bp.route("/review-result", methods=["GET"])
def review_result_page():
    return render_template("review_result.html")


@dashboard_bp.route("/history", methods=["GET"])
def history_page():
    return render_template("history.html")


# Review Summary API
@dashboard_bp.route("/dashboard/summary", methods=["GET"])
@jwt_required()
def dashboard_summary():

    current_user_id = int(get_jwt_identity())

    total_reviews = Review.query.filter_by(
        user_id=current_user_id
    ).count()

    successful_reviews = Review.query.filter_by(
        user_id=current_user_id,
        status="completed"
    ).count()

    failed_reviews = Review.query.filter_by(
        user_id=current_user_id,
        status="failed"
    ).count()

    recent_reviews = (
        Review.query
        .filter_by(user_id=current_user_id)
        .order_by(Review.created_at.desc())
        .limit(5)
        .all()
    )

    recent_data = []

    for review in recent_reviews:
        recent_data.append({
            "id": review.id,
            "filename": review.filename,
            "status": review.status,
            "created_at": review.created_at.isoformat()
        })

    return jsonify({
        "success": True,
        "summary": {
            "total_reviews": total_reviews,
            "successful_reviews": successful_reviews,
            "failed_reviews": failed_reviews
        },
        "recent_reviews": recent_data
    }), 200
