"""
Job Application Tracker - Web App
Flask backend with REST API endpoints.
"""

import csv
import io
import json
import os
from datetime import date

from flask import Flask, jsonify, render_template, request, Response

app = Flask(__name__)
DATA_FILE = "applications.json"
STATUSES = ["Applied", "Interview", "Offer", "Rejected", "Withdrawn"]


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(applications):
    with open(DATA_FILE, "w") as f:
        json.dump(applications, f, indent=2)


@app.route("/")
def index():
    return render_template("index.html", statuses=STATUSES)


@app.route("/api/applications", methods=["GET"])
def get_applications():
    status_filter = request.args.get("status")
    apps = load_data()
    if status_filter and status_filter != "All":
        apps = [a for a in apps if a["status"] == status_filter]
    return jsonify(apps)


@app.route("/api/applications", methods=["POST"])
def add_application():
    data = request.get_json()
    company = data.get("company", "").strip()
    role = data.get("role", "").strip()
    if not company or not role:
        return jsonify({"error": "Company and role are required."}), 400

    deadline = data.get("deadline", "").strip()
    if deadline:
        try:
            date.fromisoformat(deadline)
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400

    apps = load_data()
    new_app = {
        "id": max((a["id"] for a in apps), default=0) + 1,
        "company": company,
        "role": role,
        "status": "Applied",
        "date_applied": str(date.today()),
        "deadline": deadline,
        "notes": data.get("notes", "").strip(),
    }
    apps.append(new_app)
    save_data(apps)
    return jsonify(new_app), 201


@app.route("/api/applications/<int:app_id>", methods=["PUT"])
def update_application(app_id):
    data = request.get_json()
    apps = load_data()
    app_entry = next((a for a in apps if a["id"] == app_id), None)
    if not app_entry:
        return jsonify({"error": "Application not found."}), 404

    if "status" in data and data["status"] in STATUSES:
        app_entry["status"] = data["status"]
    if "notes" in data:
        app_entry["notes"] = data["notes"].strip()
    if "deadline" in data:
        deadline = data["deadline"].strip()
        if deadline:
            try:
                date.fromisoformat(deadline)
            except ValueError:
                return jsonify({"error": "Invalid date format."}), 400
        app_entry["deadline"] = deadline

    save_data(apps)
    return jsonify(app_entry)


@app.route("/api/applications/<int:app_id>", methods=["DELETE"])
def delete_application(app_id):
    apps = load_data()
    app_entry = next((a for a in apps if a["id"] == app_id), None)
    if not app_entry:
        return jsonify({"error": "Application not found."}), 404
    apps.remove(app_entry)
    save_data(apps)
    return jsonify({"message": "Deleted."})


@app.route("/api/export")
def export_csv():
    apps = load_data()
    fields = ["id", "company", "role", "status", "date_applied", "deadline", "notes"]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for a in apps:
        writer.writerow({f: a.get(f, "") for f in fields})
    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=applications.csv"
    return response


@app.route("/api/summary")
def summary():
    apps = load_data()
    counts = {s: 0 for s in STATUSES}
    for a in apps:
        counts[a["status"]] = counts.get(a["status"], 0) + 1
    today = str(date.today())
    overdue = [
        a for a in apps
        if a.get("deadline") and a["deadline"] < today
        and a["status"] not in ("Offer", "Rejected", "Withdrawn")
    ]
    return jsonify({"counts": counts, "total": len(apps), "overdue": len(overdue)})


if __name__ == "__main__":
    app.run(debug=True)
