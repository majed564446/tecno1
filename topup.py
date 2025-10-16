
from flask import Blueprint, request, session, jsonify
import sqlite3
import os

# مسار قاعدة البيانات
DB_PATH = "users.db"

# إنشاء Blueprint
topup_bp = Blueprint('topup', __name__)

# وظيفة اتصال بقاعدة البيانات
def connect_db():
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # إنشاء جدول users إذا ما كان موجود
        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT,
                balance_cents INTEGER DEFAULT 0
            )
        """)
        conn.commit()
        conn.close()
    return sqlite3.connect(DB_PATH)

# إنشاء جدول deposits إذا لم يكن موجود
def create_deposits_table():
    conn = connect_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS deposits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            amount INTEGER NOT NULL,
            txid TEXT,
            payment_type TEXT DEFAULT 'غير محددة', -- ✅ العمود الجديد
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

# إنشاء الجدول عند تحميل الـ Blueprint
create_deposits_table()

# ===== إضافة طلب إيداع جديد =====
@topup_bp.route('/topup', methods=['POST'])
def create_topup():
    if 'user_id' not in session:
        return jsonify({"error": "not logged in"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400

    amount = data.get('amount', 0)
    txid = data.get('txid', '')
    payment_type = data.get('payment_type', 'غير محددة')  # ✅ نوع الدفع

    if amount <= 0:
        return jsonify({"error": "invalid data"}), 400

    conn = connect_db()
    cursor = conn.cursor()

    # جلب اسم المستخدم من جدول users
    cursor.execute("SELECT username FROM users WHERE id=?", (session['user_id'],))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "user not found"}), 404
    username = row[0]

    # إدخال الإيداع
    with conn:
        cursor.execute(
            "INSERT INTO deposits (user_id, username, amount, txid, payment_type) VALUES (?, ?, ?, ?, ?)",
            (session['user_id'], username, amount, txid, payment_type)
        )
    conn.close()
    return jsonify({"message": "Topup request created successfully"}), 201

# ===== جلب كل الطلبات للأدمن =====
@topup_bp.route('/all_topups')
def all_topups():
    status = request.args.get('status', 'pending')
    conn = connect_db()
    cursor = conn.cursor()
    if status == 'all':
        cursor.execute("""
            SELECT d.id, u.username, u.balance_cents, d.amount, d.txid, d.payment_type, d.status, d.created_at
            FROM deposits d
            JOIN users u ON d.user_id = u.id
        """)
    else:
        cursor.execute("""
            SELECT d.id, u.username, u.balance_cents, d.amount, d.txid, d.payment_type, d.status, d.created_at
            FROM deposits d
            JOIN users u ON d.user_id = u.id
            WHERE d.status = ?
        """, (status,))
    topups = cursor.fetchall()
    conn.close()

    result = []
    for t in topups:
        result.append({
            "id": t[0],
            "username": t[1],
            "balance": t[2],
            "amount": t[3],
            "txid": t[4],
            "payment_type": t[5] or "غير محددة",  # ✅ نوع الدفع
            "status": t[6],
            "created_at": t[7]
        })
    return jsonify(result)

# ===== جلب جميع طلبات الإيداع للمستخدم الحالي =====
@topup_bp.route('/my_topups', methods=['GET'])
def get_my_topups():
    if 'user_id' not in session:
        return jsonify({"error": "not logged in"}), 401

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, amount, txid, payment_type, status, created_at FROM deposits WHERE user_id=? ORDER BY created_at DESC",
        (session['user_id'],)
    )
    rows = cursor.fetchall()
    conn.close()

    topups = [
        {
            "id": row[0],
            "amount": row[1],
            "txid": row[2],
            "payment_type": row[3] or "غير محددة",
            "status": row[4],
            "created_at": row[5]
        }
        for row in rows
    ]
    return jsonify(topups), 200
# ===== عدد طلبات شحن الرصيد المنتظرة =====
@topup_bp.route('/topups/pending_count')
def pending_topups_count():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM deposits WHERE status = 'pending'")
    count = cursor.fetchone()[0]
    conn.close()
    return jsonify({"pending_topups": count})

# ===== تحديث حالة طلب الإيداع =====
@topup_bp.route('/topup/<int:topup_id>/status', methods=['PUT'])
def update_topup_status(topup_id):
    if 'user_id' not in session:
        return jsonify({"error": "not logged in"}), 401

    data = request.get_json()
    if not data or 'status' not in data:
        return jsonify({"error": "invalid JSON"}), 400

    new_status = data['status']
    reason = data.get('reason', '')

    conn = connect_db()
    with conn:
        # جلب بيانات الطلب (user_id و amount)
        cur = conn.execute("SELECT user_id, amount FROM deposits WHERE id=?", (topup_id,))
        topup = cur.fetchone()
        if not topup:
            return jsonify({"error": "Topup not found"}), 404

        user_id, amount = topup

        # تحديث حالة الطلب وسبب الرفض
        conn.execute(
            "UPDATE deposits SET status=?, reason=? WHERE id=?",
            (new_status, reason, topup_id)
        )

        # زيادة الرصيد إذا تمت الموافقة
        if new_status == "completed":
            conn.execute(
                "UPDATE users SET balance_cents = balance_cents + ? WHERE id=?",
                (amount, user_id)
            )


    conn.close()
    return jsonify({"message": f"Topup #{topup_id} status updated to {new_status}"}), 200
