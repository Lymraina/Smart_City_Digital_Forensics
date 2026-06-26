import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "attacks.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS attacks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id TEXT,
        attack_type TEXT,
        confidence REAL,
        timestamp TEXT
    )
    """)

    conn.commit()
    conn.close()


def insert_attack(device_id, attack_type, confidence, timestamp):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO attacks (device_id, attack_type, confidence, timestamp)
    VALUES (?, ?, ?, ?)
    """, (device_id, attack_type, confidence, timestamp))

    conn.commit()
    conn.close()


def get_attacks():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT device_id, attack_type, confidence, timestamp FROM attacks")
    rows = cur.fetchall()

    conn.close()

    return [
        {
            "device_id": r[0],
            "attack_type": r[1],
            "confidence": r[2],
            "timestamp": r[3]
        }
        for r in rows
    ]