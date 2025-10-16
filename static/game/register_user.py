import sqlite3
import os
import hashlib

DB_PATH = "users.db"
PBKDF2_ITERATIONS = 200_000
SALT_BYTES = 16
HASH_BYTES = 32
ID_RANGE_START = 1000
ID_RANGE_END = 2000

def connect_db():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL UNIQUE,
        password_hash BLOB NOT NULL,
        salt BLOB NOT NULL,
        balance_cents INTEGER NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

def hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, PBKDF2_ITERATIONS, dklen=HASH_BYTES
    )

def get_next_user_id(conn) -> int:
    cur = conn.execute("SELECT id FROM users WHERE id BETWEEN ? AND ? ORDER BY id", (ID_RANGE_START, ID_RANGE_END))
    existing_ids = {row[0] for row in cur.fetchall()}
    for i in range(ID_RANGE_START, ID_RANGE_END + 1):
        if i not in existing_ids:
            return i
    raise Exception("⚠️ لا يوجد مكان لمستخدم جديد في المدى 1000-2000.")

def register_user(username, email, password):
    conn = connect_db()
    salt = os.urandom(SALT_BYTES)
    pwd_hash = hash_password(password, salt)
    user_id = get_next_user_id(conn)

    try:
        with conn:
            conn.execute("""
                INSERT INTO users (id, username, email, password_hash, salt, balance_cents)
                VALUES (?, ?, ?, ?, ?, 0)
            """, (user_id, username, email, pwd_hash, salt))
        print(f"✅ تم إنشاء المستخدم '{username}' بالمعرّف ID = {user_id}")
    except sqlite3.IntegrityError:
        print("❌ اسم المستخدم أو البريد الإلكتروني موجود بالفعل.")
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()  # إنشاء الجدول لو مش موجود

    print("🔐 تسجيل مستخدم جديد:")
    username = input("اسم المستخدم: ").strip()
    email = input("البريد الإلكتروني: ").strip()
    password = input("كلمة السر: ").strip()

    register_user(username, email, password)
