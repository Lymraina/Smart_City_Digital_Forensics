import sqlite3

conn = sqlite3.connect("attacks.db")
c = conn.cursor()

c.execute("DROP TABLE IF EXISTS attacks")

c.execute("""
CREATE TABLE attacks (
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

print("Database reset complete")
