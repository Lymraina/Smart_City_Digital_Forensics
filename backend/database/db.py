import sqlite3

DB_NAME = "attacks.db"


# ---------------------------
# CREATE TABLE
# ---------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS attacks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id TEXT,
        attack_type TEXT,
        confidence REAL,
        timestamp TEXT,
        block_hash TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------------------------
# INSERT ATTACK
# ---------------------------
def insert_attack(data):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    INSERT INTO attacks
    (device_id, attack_type, confidence, timestamp, block_hash)
    VALUES (?, ?, ?, ?, ?)
    """, (
        data["device_id"],
        data["attack_type"],
        data["confidence"],
        data["timestamp"],
        data["block_hash"]
    ))

    conn.commit()
    conn.close()


# ---------------------------
# FETCH ATTACKS
# ---------------------------
def fetch_attacks():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    SELECT
        device_id,
        attack_type,
        confidence,
        timestamp,
        block_hash
    FROM attacks
    ORDER BY id DESC
    """)

    rows = c.fetchall()
    conn.close()

    return rows