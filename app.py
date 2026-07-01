from flask import Flask, render_template, jsonify,send_file
from backend.forensics.incident import create_incident
from backend.database.db import (
    fetch_attacks,
    fetch_latest_incident,
    fetch_device_status,
    init_db
)
from backend.reports.report_generator import generate_report

app = Flask(__name__)

# Initialize DB (creates tables if not exist)
init_db()


# ---------------------------
# HOME PAGE
# ---------------------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------
# ATTACK LOGS (LIVE DATA)
# ---------------------------
@app.route("/data")
def data():
    rows = fetch_attacks()

    return jsonify([
        {
            "device_id": r[0],
            "attack_type": r[1],
            "confidence": r[2],
            "timestamp": r[3],
            "block_hash": r[4][:16] + "..."
        }
        for r in rows
    ])
# ---------------------------
# ATTACK TIMELINE
# ---------------------------
@app.route("/timeline")
def timeline():

    rows = fetch_attacks()

    rows = rows[-20:]  # Last 20 logs

    labels = []
    values = []

    for r in rows:

        labels.append(r[3].split(" ")[1])   # Time only (HH:MM:SS)

        if r[1].lower() == "benign":
            values.append(0)
        else:
            values.append(1)

    return jsonify({
        "labels": labels,
        "values": values
    })


# ---------------------------
# LATEST FORENSIC INCIDENT
# ---------------------------
@app.route("/incident")
def incident():

    row = fetch_latest_incident()

    if row is None:
        return jsonify({})

    incident = create_incident(
        device_id=row[1],
        attack_type=row[2],
        confidence=row[3],
        block_hash=row[8]
    )

    return jsonify(incident)


# ---------------------------
# DASHBOARD PAGE
# ---------------------------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard_v2.html")
@app.route("/devices")
def devices():

    rows = fetch_device_status()

    devices = []

    # Static information for each device
    info = {
        "Device_1": ("Traffic Camera", "Junction A"),
        "Device_2": ("Smart Meter", "Block B"),
        "Device_3": ("Healthcare Sensor", "City Hospital"),
        "Device_4": ("Parking Sensor", "Parking Zone A"),
        "Device_5": ("Street Light Controller", "Main Road")
    }

    for row in rows:

        name, location = info.get(
            row[0],
            ("Unknown Device", "Unknown")
        )

        devices.append({
            "device_id": row[0],
            "name": name,
            "location": location,
            "status": row[1],
            "cpu": row[2],
            "network": row[3],
            "risk": row[4]
        })

    return jsonify(devices)
@app.route("/download-report")
def download_report():

    row = fetch_latest_incident()

    if row is None:
        return "No incident found."

    incident = create_incident(
        device_id=row[1],
        attack_type=row[2],
        confidence=row[3],
        block_hash=row[8]
    )

    pdf = generate_report(incident)

    return send_file(
        pdf,
        as_attachment=True
    )



# ---------------------------
# RUN SERVER
# ---------------------------
if __name__ == "__main__":
    app.run(debug=True)