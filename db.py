import sqlite3
from pathlib import Path

# cesta k databázi
DB_PATH = Path(__file__).with_name("todo.db")

# ---------- Připojení ----------
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # výsledky budou jako dict
    return conn

# ---------- Inicializace databáze ----------
def init_db():
    conn = connect()
    with conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            due_date TEXT,              -- YYYY-MM-DD
            done INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        """)
    conn.close()

# ---------- CRUD pro uživatele ----------
def add_user(username: str):
    conn = connect()
    with conn:
        conn.execute("INSERT INTO users (username) VALUES (?)", (username,))

def list_users():
    conn = connect()
    cur = conn.execute("SELECT * FROM users ORDER BY username")
    return [dict(row) for row in cur.fetchall()]

# ---------- CRUD pro úkoly ----------
def add_task(user_id: int, title: str, description: str = None, due_date: str = None):
    conn = connect()
    with conn:
        conn.execute(
            "INSERT INTO tasks (user_id, title, description, due_date) VALUES (?, ?, ?, ?)",
            (user_id, title, description, due_date),
        )

def list_tasks(user_id: int = None, only_done: bool = False):
    conn = connect()
    query = "SELECT * FROM tasks"
    params = []
    where = []

    if user_id:
        where.append("user_id = ?")
        params.append(user_id)

    if only_done:
        where.append("done = 1")

    if where:
        query += " WHERE " + " AND ".join(where)

    query += " ORDER BY due_date IS NULL, due_date ASC"

    cur = conn.execute(query, params)
    return [dict(row) for row in cur.fetchall()]

def toggle_task(task_id: int):
    conn = connect()
    with conn:
        conn.execute(
            "UPDATE tasks SET done = CASE done WHEN 0 THEN 1 ELSE 0 END WHERE id = ?",
            (task_id,),
        )

def delete_task(task_id: int):
    conn = connect()
    with conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
