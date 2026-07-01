import sqlite3
import random

DB_NAME = "attacks.db"

# ---------------------------
# CREATE TABLES + INITIAL DATA
# ---------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Attack logs table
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

    # Device status table
    c.execute("""
    CREATE TABLE IF NOT EXISTS device_status (
        device_id TEXT PRIMARY KEY,
        status TEXT,
        cpu INTEGER,
        network INTEGER,
        risk TEXT
    )
    """)

    # Forensics incidents table
    c.execute("""
    CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id TEXT,
        device_id TEXT,
        attack_type TEXT,
        confidence REAL,
        severity TEXT,
        status TEXT,
        recommendation TEXT,
        timestamp TEXT,
        block_hash TEXT
    )
    """)

    # ---------------------------
    # INITIAL DEVICE DATA (IMPORTANT FIX)
    # ---------------------------
    c.execute("""
    INSERT OR IGNORE INTO device_status (device_id, status, cpu, network, risk)
    VALUES
    ('Device_1', 'ONLINE', 20, 120, 'LOW'),
    ('Device_2', 'ONLINE', 20, 120, 'LOW'),
    ('Device_3', 'ONLINE', 20, 120, 'LOW'),
    ('Device_4', 'ONLINE', 20, 120, 'LOW'),
    ('Device_5', 'ONLINE', 20, 120, 'LOW')
    """)

    conn.commit()
    conn.close()


# ---------------------------
# INSERT ATTACK LOG
# ---------------------------
def insert_attack(data):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    INSERT INTO attacks (
        device_id,
        attack_type,
        confidence,
        timestamp,
        block_hash
    )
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
# INSERT INCIDENT
# ---------------------------
def insert_incident(data):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    INSERT INTO incidents (
        case_id,
        device_id,
        attack_type,
        confidence,
        severity,
        status,
        recommendation,
        timestamp,
        block_hash
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["case_id"],
        data["device_id"],
        data["attack_type"],
        data["confidence"],
        data["severity"],
        data["status"],
        data["recommendation"],
        data["timestamp"],
        data["block_hash"]
    ))

    conn.commit()
    conn.close()


# ---------------------------
# FETCH ATTACK LOGS
# ---------------------------
def fetch_attacks():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    SELECT device_id, attack_type, confidence, timestamp, block_hash
    FROM attacks
    ORDER BY id DESC
    """)

    rows = c.fetchall()
    conn.close()
    return rows


# ---------------------------
# FETCH LATEST INCIDENT
# ---------------------------
def fetch_latest_incident():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    SELECT case_id, device_id, attack_type, confidence,
           severity, status, recommendation, timestamp, block_hash
    FROM incidents
    ORDER BY id DESC
    LIMIT 1
    """)

    row = c.fetchone()
    conn.close()
    return row


# ---------------------------
# DEVICE STATUS UPDATE
# ---------------------------
def update_device_status(device_id, attack_type):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    if attack_type.lower() == "benign":
        status = "ONLINE"
        cpu = random.randint(10, 30)
        network = random.randint(80, 150)
        risk = "LOW"
    else:
        status = "UNDER ATTACK"
        cpu = random.randint(85, 99)
        network = random.randint(4000, 9000)
        risk = "HIGH"

    c.execute("""
    INSERT OR REPLACE INTO device_status
    VALUES (?, ?, ?, ?, ?)
    """, (device_id, status, cpu, network, risk))

    conn.commit()
    conn.close()


# ---------------------------
# FETCH DEVICE STATUS
# ---------------------------
def fetch_device_status():

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("SELECT * FROM device_status")
    rows = c.fetchall()

    conn.close()
    return rows


# ---------------------------
# RESET DEVICE STATUS
# ---------------------------
def reset_device_status():

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    UPDATE device_status
    SET status='ONLINE',
        cpu=20,
        network=120,
        risk='LOW'
    """)

    conn.commit()
    conn.close()

def fetch_device_incident(device_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
    SELECT
        case_id,
        device_id,
        attack_type,
        confidence,
        severity,
        status,
        recommendation,
        timestamp,
        block_hash
    FROM incidents
    WHERE device_id=?
    ORDER BY id DESC
    LIMIT 1
    """, (device_id,))
    row = c.fetchone()
    conn.close()
    return row

def clear_old_logs(max_logs=150):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
        DELETE FROM attacks
        WHERE id NOT IN (
            SELECT id
            FROM attacks
            ORDER BY id DESC
            LIMIT ?
        )
    """, (max_logs,))

    conn.commit()
    conn.close()