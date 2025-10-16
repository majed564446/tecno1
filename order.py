from flask import Blueprint, request, session, jsonify
import sqlite3
import os

# مسار قاعدة البيانات
DB_PATH = "users.db"

# إنشاء Blueprint
order_bp = Blueprint('order', __name__)

# اتصال بقاعدة البيانات
def connect_db():
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        # إنشاء جدول users إذا لم يكن موجود
        conn.execute("""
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

# إنشاء جدول الطلبات إذا لم يكن موجود
def create_orders_table():
    conn = connect_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            user_input_Id TEXT,   -- العمود الجديد
            game TEXT,
            title TEXT,
            quantity INTEGER,
            price REAL,
            image TEXT,
            status TEXT DEFAULT 'قيد الانتظار',
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

# إضافة العمود لو الجدول موجود مسبقاً بدون العمود
conn = connect_db()
try:
    conn.execute("ALTER TABLE orders ADD COLUMN user_input_Id TEXT;")
except sqlite3.OperationalError:
    pass  # العمود موجود مسبقاً
conn.commit()
conn.close()

create_orders_table()

# ===== إضافة طلب جديد =====
@order_bp.route("/api/add_order", methods=["POST"])
def add_order():
    if 'user_id' not in session:
        return jsonify({"success": False, "error": "not logged in"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "invalid JSON"}), 400

    user_id = session['user_id']
    game = data.get("game")
    title = data.get("title")
    quantity = data.get("quantity", 1)
    price = data.get("price", 0)
    image = data.get("image", "")
    user_input_Id = data.get("user_input_Id", "")  # العمود الجديد

    if not title or not game or quantity <= 0 or price <= 0:
        return jsonify({"success": False, "error": "invalid data"}), 400

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT balance_cents FROM users WHERE id=?", (user_id,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return jsonify({"success": False, "error": "user not found"}), 404

    balance_cents = user[0]
    total_price_cents = int(price * 100)

    if balance_cents < total_price_cents:
        conn.close()
        return jsonify({"success": False, "error": "رصيد المستخدم غير كافي"}), 400

    new_balance = balance_cents - total_price_cents
    with conn:
        conn.execute("UPDATE users SET balance_cents=? WHERE id=?", (new_balance, user_id))
        conn.execute("""
            INSERT INTO orders (user_id, user_input_Id, game, title, quantity, price, image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, user_input_Id, game, title, quantity, price, image))
    conn.close()

    return jsonify({
        "success": True,
        "message": "تم إنشاء الطلب بنجاح",
        "new_balance_cents": new_balance
    }), 201

# ===== جلب كل الطلبات للأدمن =====
@order_bp.route("/api/all_orders", methods=["GET"])
def all_orders():
    if not session.get('is_admin'):
        return jsonify({"success": False, "error": "not authorized"}), 401

    from_date = request.args.get("from")  # yyyy-mm-dd
    to_date = request.args.get("to")      # yyyy-mm-dd

    query = """
        SELECT o.id, u.username, o.user_input_Id, o.game, o.title, o.quantity, o.price, o.image, o.status, o.date
        FROM orders o
        JOIN users u ON o.user_id = u.id
        WHERE 1=1
    """
    params = []

    if from_date:
        query += " AND date(o.date) >= date(?)"
        params.append(from_date)
    if to_date:
        query += " AND date(o.date) <= date(?)"
        params.append(to_date)

    query += " ORDER BY o.date DESC"

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    orders = [{
        "id": r[0],
        "username": r[1],
        "user_input_Id": r[2],
        "game": r[3],
        "title": r[4],
        "quantity": r[5],
        "price": r[6],
        "image": r[7],
        "status": r[8],
        "date": r[9]
    } for r in rows]

    return jsonify({"success": True, "orders": orders}), 200

# ===== تحديث حالة الطلب =====
@order_bp.route("/api/order/<int:order_id>/status", methods=["PUT"])
def update_order_status(order_id):
    if not session.get('is_admin'):
        return jsonify({"success": False, "error": "not authorized"}), 401

    data = request.get_json()
    new_status = data.get("status")
    if not new_status:
        return jsonify({"success": False, "error": "status missing"}), 400

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, quantity, price, status FROM orders WHERE id=?", (order_id,))
    order = cursor.fetchone()
    if not order:
        conn.close()
        return jsonify({"success": False, "error": "order not found"}), 404

    user_id, quantity, price, current_status = order
    total_price_cents = int(price * 100 * quantity)

    with conn:
        if new_status == "مرفوض" and current_status == "قيد الانتظار":
            cursor.execute("UPDATE users SET balance_cents = balance_cents + ? WHERE id=?", (total_price_cents, user_id))
        cursor.execute("UPDATE orders SET status=? WHERE id=?", (new_status, order_id))

    conn.close()
    return jsonify({"success": True, "message": f"Order #{order_id} status updated to {new_status}"}), 200

# ===== جلب الطلبات الخاصة بالمستخدم =====
@order_bp.route("/api/my_orders", methods=["GET"])
def my_orders():
    if "user_id" not in session:
        return jsonify([]), 200

    conn = connect_db()
    c = conn.cursor()
    c.execute("""
        SELECT id, user_input_Id, game, title, quantity, price, image, status, date
        FROM orders
        WHERE user_id = ?
        ORDER BY date DESC
    """, (session["user_id"],))
    rows = c.fetchall()
    conn.close()

    orders = [{
        "id": r[0],
        "user_input_Id": r[1],  # العمود الجديد
        "game": r[2],
        "title": r[3],
        "quantity": r[4],
        "price": r[5],
        "image": r[6],
        "status": r[7],
        "created_at": r[8],
    } for r in rows]

    return jsonify(orders), 200
