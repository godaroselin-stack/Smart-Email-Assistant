import sqlite3

DB_NAME = "email_history.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT,
            tone TEXT,
            email TEXT,
            result TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_email(task, tone, email, result):
    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        """INSERT INTO history (task, tone, email, result)
        VALUES (?, ?, ?, ?)""",
        (task, tone, email, result)
    )

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect(DB_NAME)

    rows = conn.execute(
        "SELECT * FROM history ORDER BY id DESC"
    ).fetchall()

    conn.close()
    return rows


def clear_history():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("DELETE FROM history")
    conn.commit()
    conn.close()