import json
import os
import socket
import threading
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv()
app = Flask(__name__)

# Every API call is appended to this file. Inside the container it lives in
# the container's writable layer, so it disappears when the container is
# removed, unless /app/data is mounted as a volume.
LOG_FILE = os.getenv("API_LOG_FILE", "data/api_calls.json")
log_dir = os.path.dirname(LOG_FILE)
if log_dir:
    os.makedirs(log_dir, exist_ok=True)
_log_lock = threading.Lock()


def read_api_calls():
    try:
        with open(LOG_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_api_call(entry):
    with _log_lock:
        calls = read_api_calls()
        calls.append(entry)
        tmp_path = LOG_FILE + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(calls, f, indent=2)
        os.replace(tmp_path, LOG_FILE)


@app.after_request
def log_api_call(response):
    if request.path != "/api-calls":
        save_api_call({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "method": request.method,
            "path": request.full_path.rstrip("?"),
            "status": response.status_code,
            "remote_addr": request.remote_addr,
            "container": socket.gethostname(),
        })
    return response

students = [
    {"id": 1, "name": "Alice", "course": "QA Automation"},
    {"id": 2, "name": "Bob", "course": "DevOps"},
    {"id": 3, "name": "Charlie", "course": "Python"}
]

@app.route("/health2")
def health2():
    return jsonify({"status": "healthy2"})

@app.route("/health3")
def health2():
    return jsonify({"status": "healthy3"})

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to the QA Students API, made by Jacob the 2nd",
        "version": "6.1"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


@app.route("/students")
def get_students():
    print("Called /students")
    return jsonify(students)


@app.route("/students/<int:student_id>")
def get_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student)


@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    student_id = data.get("id")
    name = data.get("name")
    course = data.get("course")

    if not isinstance(student_id, int) or isinstance(student_id, bool):
        return jsonify({"error": "'id' is required and must be an integer"}), 400
    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "'name' is required and must be a non-empty string"}), 400
    if not isinstance(course, str) or not course.strip():
        return jsonify({"error": "'course' is required and must be a non-empty string"}), 400

    if any(s["id"] == student_id for s in students):
        return jsonify({"error": f"Student with id {student_id} already exists"}), 409

    student = {"id": student_id, "name": name.strip(), "course": course.strip()}
    students.append(student)
    return jsonify(student), 201


@app.route("/api-calls")
def get_api_calls():
    return jsonify(read_api_calls())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=6000)
