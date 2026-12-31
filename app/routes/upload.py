
import os
import uuid

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename

upload_bp = Blueprint("upload", __name__)

ALLOWED_EXTENSIONS = {"py"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@upload_bp.route("/upload", methods=["POST"])
@jwt_required()
def upload_file():

    if "file" not in request.files:
        return jsonify({
            "success": False,
            "message": "No file selected."
        }), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({
            "success": False,
            "message": "Please select a file."
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "message": "Only Python (.py) files are allowed."
        }), 400

    original_filename = secure_filename(file.filename)

    if not original_filename:
        return jsonify({
            "success": False,
            "message": "Invalid filename."
        }), 400

    unique_filename = f"{uuid.uuid4().hex}_{original_filename}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, unique_filename)

    file.save(file_path)

    return jsonify({
        "success": True,
        "message": "Python file uploaded successfully.",
        "filename": original_filename,
        "stored_filename": unique_filename
    }), 201
