from flask import Flask, render_template, jsonify
from backend.database.db import fetch_attacks, init_db

app = Flask(__name__)

# Create the database/table if it doesn't exist
init_db()

@app.route("/")
def home():
    return render_template("index.html")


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


if __name__ == "__main__":
    app.run(debug=True)