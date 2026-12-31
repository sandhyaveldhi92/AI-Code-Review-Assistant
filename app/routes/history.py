
from flask import Blueprint, render_template
from flask_jwt_extended import jwt_required

history_bp = Blueprint("history", __name__)


@history_bp.route("/history", methods=["GET"])
def history_page():
    """Display the review history page."""
    return render_template("history.html")