import sqlite3

DB_NAME = "tarot.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS decks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deck_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                upright_keywords TEXT NOT NULL,
                upright_meaning TEXT NOT NULL,
                reversed_keywords TEXT NOT NULL,
                reversed_meaning TEXT NOT NULL,
                FOREIGN KEY (deck_id) REFERENCES decks (id) ON DELETE CASCADE
            );
        """)

def add_deck(name, description=""):
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO decks (name, description) VALUES (?, ?)",
                (name.strip(), description.strip())
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None

def get_decks():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM decks ORDER BY id").fetchall()

def add_card(deck_id, name, up_kw, up_mean, rev_kw, rev_mean):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO cards (
                deck_id, name, upright_keywords, upright_meaning,
                reversed_keywords, reversed_meaning
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            deck_id, name.strip(), up_kw.strip(), up_mean.strip(),
            rev_kw.strip(), rev_mean.strip()
        ))

def get_cards_by_deck(deck_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM cards WHERE deck_id = ?", (deck_id,)
        ).fetchall()


def bulk_add_cards(deck_id, cards_data):
    """
    cards_data: list of tuples
    (name, upright_keywords, upright_meaning, reversed_keywords, reversed_meaning)
    """
    rows = [
        (
            deck_id,
            name.strip(),
            up_kw.strip(),
            up_mean.strip(),
            rev_kw.strip(),
            rev_mean.strip()
        )
        for name, up_kw, up_mean, rev_kw, rev_mean in cards_data
    ]
    with get_connection() as conn:
        conn.executemany("""
            INSERT INTO cards (
                deck_id, name, upright_keywords, upright_meaning,
                reversed_keywords, reversed_meaning
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, rows)
    return len(rows)

def delete_deck(deck_id):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM decks WHERE id = ?", (deck_id,))
        return cursor.rowcount > 0
