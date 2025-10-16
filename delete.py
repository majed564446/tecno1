import sqlite3
import os

DB_PATH = "users.db"

def reset_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("✅ تم حذف قاعدة البيانات بالكامل.")
    else:
        print("⚠️ قاعدة البيانات غير موجودة.")

    # إعادة إنشاء الجداول فارغة
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # جدول المستخدمين
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash BLOB NOT NULL,
            salt BLOB NOT NULL,
            balance_cents INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # جدول الطلبات (deposits)
    cursor.execute("""
        CREATE TABLE deposits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            amount INTEGER NOT NULL,
            txid TEXT,
            payment_type TEXT DEFAULT 'غير محددة',
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
    print("✅ تم إعادة إنشاء الجداول فارغة بنجاح.")

if __name__ == "__main__":
    reset_database()
