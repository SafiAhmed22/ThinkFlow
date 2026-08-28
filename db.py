import sqlite3

# Create (or connect if already exists)
conn = sqlite3.connect("thinkflow.db")

# Create cursor
cur = conn.cursor()

# Create tables
cur.execute("""
CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,
    role TEXT,
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS session_summary (
    session_id TEXT PRIMARY KEY,
    summary TEXT
)
""")

conn.commit()
conn.close()

# Insert test data
conn = sqlite3.connect("thinkflow.db")
cur = conn.cursor()
cur.execute("INSERT INTO chat_history (session_id, role, message) VALUES (?, ?, ?)",
            ("safi", "user", "Hello, this is Safi!"))
conn.commit()

# Fetch last messages
cur.execute("SELECT role, message FROM chat_history WHERE session_id=? ORDER BY id DESC LIMIT 5", ("safi",))
rows = cur.fetchall()
for row in rows:
    print(row)

conn.close()