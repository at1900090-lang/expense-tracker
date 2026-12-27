"""database.py — saara data save/load yahin hota hai (sqlite3).

Data expense_tracker.db file mein save rehta hai, jo pehli baar
code chalane par apne aap ban jaati hai.
"""

import hashlib
import os
import sqlite3
from datetime import date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "expense_tracker.db")
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Entertainment",
              "Health", "Education", "Other"]


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Tables banao; pehli baar admin + demo user bhi banao."""
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role     TEXT NOT NULL DEFAULT 'user'
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            amount   REAL NOT NULL,
            category TEXT NOT NULL,
            note     TEXT DEFAULT '',
            date     TEXT NOT NULL
        );
    """)
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                     ("admin", hash_password("admin123"), "admin"))
        cur = conn.execute(
            "INSERT INTO users(username,password,role) VALUES(?,?,?)",
            ("demo", hash_password("demo123"), "user"))
        today = date.today().isoformat()
        samples = [(450, "Food", "Lunch with friends"),
                   (1200, "Travel", "Petrol"),
                   (799, "Shopping", "T-shirt"),
                   (350, "Bills", "Mobile recharge"),
                   (600, "Entertainment", "Movie ticket")]
        conn.executemany(
            "INSERT INTO expenses(user_id,amount,category,note,date) "
            "VALUES(?,?,?,?,?)",
            [(cur.lastrowid, a, c, n, today) for a, c, n in samples])
    conn.commit()
    conn.close()


def register_user(username, password):
    """Naya normal user banao. Username pehle se ho toh False."""
    conn = get_conn()
    try:
        conn.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                     (username, hash_password(password), "user"))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def check_login(username, password, role):
    """role 'user' ya 'admin' — dono ka login alag check hota hai."""
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=? AND role=?",
        (username, hash_password(password), role)).fetchone()
    conn.close()
    return dict(row) if row else None


def add_expense(user_id, amount, category, note, when):
    conn = get_conn()
    conn.execute(
        "INSERT INTO expenses(user_id,amount,category,note,date) "
        "VALUES(?,?,?,?,?)", (user_id, amount, category, note, when))
    conn.commit()
    conn.close()


def delete_expense(expense_id):
    conn = get_conn()
    conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    conn.commit()
    conn.close()


def user_expenses(user_id, category=None):
    """Sirf usi user ke expenses."""
    conn = get_conn()
    if category and category != "All":
        rows = conn.execute(
            "SELECT * FROM expenses WHERE user_id=? AND category=? "
            "ORDER BY date DESC, id DESC", (user_id, category)).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM expenses WHERE user_id=? "
            "ORDER BY date DESC, id DESC", (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def category_totals(user_id=None):
    """Chart ke liye. user_id None ho toh sab users ka total (admin)."""
    conn = get_conn()
    if user_id is None:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses "
            "GROUP BY category ORDER BY total DESC").fetchall()
    else:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses "
            "WHERE user_id=? GROUP BY category ORDER BY total DESC",
            (user_id,)).fetchall()
    conn.close()
    return [(r["category"], r["total"]) for r in rows]


def admin_all_users():
    conn = get_conn()
    rows = conn.execute("""
        SELECT u.id, u.username, u.role,
               COUNT(e.id) AS expense_count,
               COALESCE(SUM(e.amount), 0) AS total_spent
        FROM users u LEFT JOIN expenses e ON e.user_id = u.id
        GROUP BY u.id ORDER BY u.id""").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def admin_all_expenses():
    """Admin ke liye: sab users ke saare expenses."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT e.id, u.username, e.amount, e.category, e.note, e.date
        FROM expenses e JOIN users u ON u.id = e.user_id
        ORDER BY e.date DESC, e.id DESC""").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def admin_delete_user(user_id):
    conn = get_conn()
    conn.execute("DELETE FROM users WHERE id=? AND role='user'", (user_id,))
    conn.commit()
    conn.close()
