from flask import Flask, jsonify, request
from flask_cors import CORS

import db

app = Flask(__name__)
CORS(app)

# Instructions:
# - Use the functions in backend/db.py in your implementation.
# - You are free to use additional data structures in your solution
# - You must define and tell your tutor one edge case you have devised and how you have addressed this


def _error(message):
    return jsonify({"error": message}), 404


def _request_data():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")
    return data


def _clean_text(data, field, required=False):
    if field not in data:
        if required:
            raise ValueError(f"Missing required field: {field}")
        return None

    value = data[field]
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")

    value = value.strip()
    if required and value == "":
        raise ValueError(f"{field} cannot be empty")
    if value == "":
        raise ValueError(f"{field} cannot be empty")
    return value


def _clean_mark(data):
    if "mark" not in data or data["mark"] in (None, ""):
        return None

    value = data["mark"]
    if isinstance(value, bool):
        raise ValueError("mark must be a number")

    try:
        mark = int(value)
    except (TypeError, ValueError):
        raise ValueError("mark must be a number")

    if mark < 0 or mark > 100:
        raise ValueError("mark must be between 0 and 100")
    return mark


@app.route("/students")
def get_students():
    """
    Route to fetch all students from the database
    return: Array of student objects
    """
    try:
        return jsonify(db.get_all_students()), 200
    except Exception:
        return _error("Failed to fetch students")


@app.route("/students", methods=["POST"])
def create_student():
    """
    Route to create a new student
    param name: The name of the student (from request body)
    param course: The course the student is enrolled in (from request body)
    param mark: The mark the student received (from request body)
    return: The created student if successful
    """

    try:
        student_data = _request_data()
        name = _clean_text(student_data, "name", required=True)
        course = _clean_text(student_data, "course", required=True)
        mark = _clean_mark(student_data)
        return jsonify(db.insert_student(name, course, mark)), 200
    except Exception as e:
        return _error(str(e))


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    """
    Route to update student details by id
    param name: The name of the student (from request body)
    param course: The course the student is enrolled in (from request body)
    param mark: The mark the student received (from request body)
    return: The updated student if successful
    """
    try:
        student_data = _request_data()
        name = _clean_text(student_data, "name") if "name" in student_data else None
        course = _clean_text(student_data, "course") if "course" in student_data else None
        mark = _clean_mark(student_data) if "mark" in student_data else None

        updated = db.update_student(student_id, name=name, course=course, mark=mark)
        if updated is None:
            return _error("Student not found")
        return jsonify(updated), 200
    except Exception as e:
        return _error(str(e))


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    """
    Route to delete student by id
    return: The deleted student
    """
    try:
        deleted = db.delete_student(student_id)
        if deleted is None:
            return _error("Student not found")
        return jsonify(deleted), 200
    except Exception:
        return _error("Failed to delete student")


@app.route("/stats")
def get_stats():
    """
    Route to show the stats of all student marks 
    return: An object with the stats (count, average, min, max)
    """
    try:
        students = db.get_all_students()
        marks = [
            student["mark"]
            for student in students
            if isinstance(student.get("mark"), int)
        ]

        if not marks:
            return jsonify({
                "count": 0,
                "average": 0,
                "min": None,
                "max": None,
            }), 200

        return jsonify({
            "count": len(marks),
            "average": round(sum(marks) / len(marks), 2),
            "min": min(marks),
            "max": max(marks),
        }), 200
    except Exception:
        return _error("Failed to calculate stats")


@app.route("/")
def health():
    """Health check."""
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
