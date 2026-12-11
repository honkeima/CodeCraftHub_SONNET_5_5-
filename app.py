"""
CodeCraftHub - A simple REST API for tracking courses you want to learn.

All data is stored in a JSON file called courses.json.
Run with:  python app.py
"""

from flask import Flask, jsonify, request
from datetime import datetime
import json
import os

app = Flask(__name__)

DATA_FILE = "courses.json"
VALID_STATUSES = ["Not Started", "In Progress", "Completed"]
REQUIRED_FIELDS = ["name", "description", "target_date", "status"]


# ---------- Storage helpers ----------

def ensure_data_file():
    """Create courses.json with an empty list if it doesn't exist."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)


def load_courses():
    """Read all courses from the file. May raise OSError or JSONDecodeError."""
    ensure_data_file()
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_courses(courses):
    """Write all courses to the file. May raise OSError."""
    with open(DATA_FILE, "w") as f:
        json.dump(courses, f, indent=2)


def get_next_id(courses):
    """IDs start at 1 and always increase (never reused after a delete)."""
    return max((c["id"] for c in courses), default=0) + 1


# ---------- Validation ----------

def validate_course_data(data, require_all=True):
    """
    Return an error message string if the data is invalid, else None.
    require_all=True for POST (all fields needed), False for PUT.
    """
    if not isinstance(data, dict) or not data:
        return "Request body must be a non-empty JSON object"

    if require_all:
        for field in REQUIRED_FIELDS:
            if field not in data or not str(data[field]).strip():
                return f"Missing required field: {field}"

    for field in ["name", "description"]:
        if field in data and not str(data[field]).strip():
            return f"Field cannot be empty: {field}"

    if "status" in data and data["status"] not in VALID_STATUSES:
        return f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}"

    if "target_date" in data:
        try:
            datetime.strptime(str(data["target_date"]), "%Y-%m-%d")
        except ValueError:
            return "target_date must use the format YYYY-MM-DD"

    return None


# ---------- Error handlers ----------

@app.errorhandler(OSError)
def handle_file_error(e):
    """Any file read/write problem returns a clean 500 error."""
    return jsonify({"error": "Could not read or write the data file"}), 500

@app.errorhandler(json.JSONDecodeError)
def handle_bad_json_file(e):
    """courses.json exists but contains invalid JSON."""
    return jsonify({"error": "courses.json is corrupted"}), 500


# ---------- Routes ----------

@app.route("/api/courses", methods=["POST"])
def create_course():
    """Add a new course."""
    data = request.get_json(silent=True)
    error = validate_course_data(data, require_all=True)
    if error:
        return jsonify({"error": error}), 400

    courses = load_courses()
    course = {
        "id": get_next_id(courses),
        "name": str(data["name"]).strip(),
        "description": str(data["description"]).strip(),
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    courses.append(course)
    save_courses(courses)
    return jsonify(course), 201


@app.route("/api/courses", methods=["GET"])
def get_courses():
    """Get all courses."""
    return jsonify(load_courses()), 200


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    """Get one course by ID."""
    for course in load_courses():
        if course["id"] == course_id:
            return jsonify(course), 200
    return jsonify({"error": "Course not found"}), 404


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    """Update one or more fields of a course."""
    data = request.get_json(silent=True)
    error = validate_course_data(data, require_all=False)
    if error:
        return jsonify({"error": error}), 400

    courses = load_courses()
    for course in courses:
        if course["id"] == course_id:
            for field in ["name", "description", "target_date", "status"]:
                if field in data:
                    value = data[field]
                    course[field] = value.strip() if isinstance(value, str) else value
            save_courses(courses)
            return jsonify(course), 200
    return jsonify({"error": "Course not found"}), 404


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    """Delete a course by ID."""
    courses = load_courses()
    for course in courses:
        if course["id"] == course_id:
            courses.remove(course)
            save_courses(courses)
            return jsonify({"message": "Course deleted"}), 200
    return jsonify({"error": "Course not found"}), 404


if __name__ == "__main__":
    ensure_data_file()
    app.run(debug=True)