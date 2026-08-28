import sqlite3
import uuid
import getpass
from google import genai
from google.colab import userdata

# Gemini API
API_KEY = "AIzaSyC2aLI0vUuQrbI2O9H6TXh7NytksXske0o"
client = genai.Client(api_key=API_KEY)

DB_PATH = "thinkflow.db"

# ------------------ Database Setup ------------------ #
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS chat_sessions (
        session_id TEXT PRIMARY KEY,
        user_id INTEGER,
        name TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(user_id)
    )
    """)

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

# ------------------ User Auth ------------------ #
def signup():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    username = input("Choose a username: ").strip()
    password = getpass.getpass("Choose a password: ").strip()

    try:
        cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        print("✅ Signup successful. You can now log in.")
    except sqlite3.IntegrityError:
        print("❌ Username already exists.")
    conn.close()

def login():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    username = input("Username: ").strip()
    password = getpass.getpass("Password: ").strip()

    cur.execute("SELECT user_id FROM users WHERE username=? AND password=?", (username, password))
    row = cur.fetchone()
    conn.close()

    if row:
        print(f"✅ Welcome back, {username}!")
        return row[0], username
    else:
        print("❌ Invalid login.")
        return None, None

# ------------------ Session Management ------------------ #
def create_session(user_id, name=None):
    session_id = str(uuid.uuid4())
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO chat_sessions (session_id, user_id, name) VALUES (?, ?, ?)", (session_id, user_id, name or "Untitled"))
    conn.commit()
    conn.close()
    return session_id

def update_session_name(session_id, name):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE chat_sessions SET name=? WHERE session_id=?", (name, session_id))
    conn.commit()
    conn.close()

def list_sessions(user_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT session_id, name, created_at FROM chat_sessions WHERE user_id=? ORDER BY created_at DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

# ------------------ Chat Memory ------------------ #
def save_message(session_id, role, message):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO chat_history (session_id, role, message) VALUES (?, ?, ?)", (session_id, role, message))
    conn.commit()
    conn.close()

def fetch_recent_history(session_id, limit=20):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT role, message FROM chat_history WHERE session_id=? AND role IN ('user','model') ORDER BY id DESC LIMIT ?", (session_id, limit))
    rows = cur.fetchall()
    conn.close()
    return [{"role": role, "parts": [{"text": msg}]} for role, msg in reversed(rows)]

def count_messages(session_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM chat_history WHERE session_id=?", (session_id,))
    count = cur.fetchone()[0]
    conn.close()
    return count

def fetch_old_messages(session_id, limit=50):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT role, message FROM chat_history WHERE session_id=? AND role IN ('user','model') ORDER BY id ASC LIMIT ?", (session_id, limit))
    rows = cur.fetchall()
    conn.close()
    return [{"role": role, "parts": [{"text": msg}]} for role, msg in rows]

def save_summary(session_id, summary):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("REPLACE INTO session_summary (session_id, summary) VALUES (?, ?)", (session_id, summary))
    conn.commit()
    conn.close()

def fetch_summary(session_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT summary FROM session_summary WHERE session_id=?", (session_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

# ------------------ Summarization ------------------ #
def maybe_summarize(session_id):
    if count_messages(session_id) > 5:
        old_messages = fetch_old_messages(session_id, limit=50)
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=old_messages + [{"role": "user", "parts": [{"text": "Summarize this conversation briefly."}]}]
        )
        summary = response.text
        save_summary(session_id, summary)

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("DELETE FROM chat_history WHERE session_id=? AND id IN (SELECT id FROM chat_history WHERE session_id=? ORDER BY id ASC LIMIT 50)", (session_id, session_id))
        conn.commit()
        conn.close()

# ------------------ Chatbot ------------------ #
def start_chat(user_id, session_id=None):
    if not session_id:
        session_id = create_session(user_id)
        print(f"\n✨ New conversation started (id: {session_id})")

    print(f"\n🤖 ThinkFlow Chatbot (Gemini) - Session: {session_id}")
    print("Type 'exit' to quit\n")

    first_message = True

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Bot: Goodbye! 👋")
            break

        save_message(session_id, "user", user_input)

        if first_message:
            response = client.models.generate_content(
                model="gemini-1.5-flash",
                contents=[{"role": "user", "parts": [{"text": f"Generate a short, 3-5 word title for this conversation: {user_input}"}]}]
            )
            title = response.text.strip()
            update_session_name(session_id, title)
            print(f"📝 Session titled: {title}")
            first_message = False

        context = []
        summary = fetch_summary(session_id)
        if summary:
            context.append({"role": "user", "parts": [{"text": f"(Earlier summary): {summary}"}]})
        context += fetch_recent_history(session_id, limit=20)

        response = client.models.generate_content(model="gemini-1.5-flash", contents=context)
        bot_reply = response.text

        save_message(session_id, "model", bot_reply)
        print(f"Bot: {bot_reply}")

        maybe_summarize(session_id)

# ------------------ Main Menu ------------------ #
def main_menu():
    init_db()
    print("===== Welcome to ThinkFlow =====")

    user_id = None
    username = None

    while not user_id:
        print("\n1. Login\n2. Signup\n3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            user_id, username = login()
        elif choice == "2":
            signup()
        elif choice == "3":
            print("Goodbye!")
            return
        else:
            print("Invalid choice.")

    while True:
        print(f"\n===== {username}'s Dashboard =====")
        print("1. Start new chat")
        print("2. List chats")
        print("3. Continue chat")
        print("4. Logout")

        choice = input("Choose: ").strip()

        if choice == "1":
            start_chat(user_id)
        elif choice == "2":
            sessions = list_sessions(user_id)
            if not sessions:
                print("No chats found.")
            else:
                for i, (sid, name, created) in enumerate(sessions, 1):
                    print(f"{i}. {name} ({created}) - id: {sid}")
        elif choice == "3":
            session_id = input("Enter session id: ").strip()
            start_chat(user_id, session_id)
        elif choice == "4":
            print("Logging out...")
            break
        else:
            print("Invalid choice.")

# ------------------ Run ------------------ #
if __name__ == "__main__":
    main_menu()
