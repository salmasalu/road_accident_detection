import sqlite3

DB_PATH = "events.db"


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                time TEXT,
                camera TEXT,
                location TEXT,
                level TEXT,
                score INTEGER,
                summary TEXT
            )
        """)

        conn.commit()


def insert_event(event):
    try:
        with get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO events (
                    time,
                    camera,
                    location,
                    level,
                    score,
                    summary
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                event["time"],
                event["camera"],
                event["location"],
                event["level"],
                event["score"],
                event.get("summary", "")
            ))

            conn.commit()

    except Exception as e:
        print(f"Database insert error: {e}")


def get_events(limit=20):
    try:
        with get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    time,
                    camera,
                    location,
                    level,
                    score,
                    summary
                FROM events
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))

            rows = cursor.fetchall()

            return [
                {
                    "time": row[0],
                    "camera": row[1],
                    "location": row[2],
                    "level": row[3],
                    "score": row[4],
                    "summary": row[5]
                }
                for row in rows
            ]

    except Exception as e:
        print(f"Database read error: {e}")
        return []


def clear_events():
    try:
        with get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("DELETE FROM events")

            conn.commit()

    except Exception as e:
        print(f"Database clear error: {e}")


# Automatically create DB on startup
init_db()