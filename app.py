from flask import Flask, request, session, redirect, render_template, url_for, jsonify
import sqlite3
import os
import hashlib
import os
import secrets
from flask import Flask

app = Flask(__name__)

# توليد secret key قوي بشكل عشوائي (32 بايت => 64 حرف HEX)
app.secret_key = secrets.token_hex(32)

# ==== إعداد Flask ====



# ==== إعدادات قاعدة البيانات ====
DB_PATH = "users.db"
PBKDF2_ITERATIONS = 200_000
SALT_BYTES = 16
HASH_BYTES = 32
ID_RANGE_START = 1000
ID_RANGE_END = 2000

# ==== وظائف قاعدة البيانات ====
def connect_db():
    return sqlite3.connect(DB_PATH)

def hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS, dklen=HASH_BYTES)

def get_next_user_id(conn) -> int:
    cur = conn.execute("SELECT id FROM users WHERE id BETWEEN ? AND ? ORDER BY id", (ID_RANGE_START, ID_RANGE_END))
    existing_ids = {row[0] for row in cur.fetchall()}
    for i in range(ID_RANGE_START, ID_RANGE_END + 1):
        if i not in existing_ids:
            return i
    raise Exception("لا يوجد مكان لمستخدم جديد في المدى 1000-2000.")

def register_user(username, email, password):
    conn = connect_db()
    salt = os.urandom(SALT_BYTES)
    pwd_hash = hash_password(password, salt)
    user_id = get_next_user_id(conn)
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (id, username, email, password_hash, salt, balance_cents) VALUES (?, ?, ?, ?, ?, 0)",
                
                (user_id, username, email, pwd_hash, salt),
            )
        return True, f"تم إنشاء المستخدم '{username}' بالمعرّف ID = {user_id}"
    except sqlite3.IntegrityError:
        return False, "اسم المستخدم أو البريد الإلكتروني موجود بالفعل."
    finally:
        conn.close()

def verify_password(stored_hash, stored_salt, password_attempt):
    attempt_hash = hash_password(password_attempt, stored_salt)
    return attempt_hash == stored_hash

# ==== Blueprint Topup ====
from flask import Blueprint

topup_bp = Blueprint('topup', __name__)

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
            payment_type TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

create_deposits_table()

@topup_bp.route('/topup', methods=['POST'])
def create_topup():
    if 'user_id' not in session:
        return jsonify({"error": "not logged in"}), 401
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    username = data.get('username', '')
    amount = data.get('amount', 0)
    txid = data.get('txid', '')
    payment_type = data.get("payment_type" , "")
    if not username or amount <= 0:
        return jsonify({"error": "invalid data"}), 400
    conn = connect_db()
    with conn:
        conn.execute("INSERT INTO deposits (user_id, username, amount, txid , payment_type) VALUES (?, ?, ?, ? , ?)",
                     (session['user_id'], username, amount, txid , payment_type))
    conn.close()
    return jsonify({"message": "Topup request created successfully"}), 201
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    message = ''
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password'].strip()
        # تحقق من بيانات المسؤول هنا (مثلاً hardcoded أو من DB)
        if email == "admin@example.com" and password == "1234":
            session['is_admin'] = True
            return redirect(url_for('admin1'))
        message = "البريد الإلكتروني أو كلمة المرور غير صحيحة."
    return render_template('admin_login.html', message=message)
@app.route('/all_topups', methods=['GET'])
def all_topups():
    if not session.get('is_admin'):
        return jsonify({"error": "not authorized"}), 401
    conn = connect_db()
    # users = conn.execute("SELECT username,  FROM users").fetchall()
    rows = conn.execute("SELECT * FROM deposits ORDER BY created_at DESC").fetchall()
    conn.close()
    topups = []
    
    for r in rows:
        topups.append({
            "id": r[0],
            "user_id": r[1],
            "username": r[2],
            "amount": r[3],
            "txid": r[4],
            "payment_type": r[5] or "غير محدد",

            "status": r[6],
            "created_at": r[7]
        })
    return jsonify(topups)  





@topup_bp.route('/my_topups', methods=['GET'])
def get_my_topups():
    if 'user_id' not in session:
        return jsonify({"error": "not logged in"}), 401

    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT d.id, d.amount, d.txid, d.payment_type, d.status, d.created_at, u.username
        FROM deposits d
        JOIN users u ON d.user_id = u.id
        WHERE d.user_id = ?
        ORDER BY d.created_at DESC
    """, (session['user_id'],))

    rows = cursor.fetchall()
    conn.close()

    topups = [
        {
            "id": row[0],
            "amount": row[1],
            "txid": row[2],
            "payment_type": row[3] or "غير محدد",
            "status": row[4],
            "created_at": row[5],
            "username": row[6]
        }
        for row in rows
    ]
    return jsonify(topups), 200


@topup_bp.route('/topup/<int:topup_id>/status', methods=['PUT'])
def update_topup_status(topup_id):
    if 'user_id' not in session:
        return jsonify({"error": "not logged in"}), 401
    data = request.get_json()
    if not data or 'status' not in data:
        return jsonify({"error": "invalid JSON"}), 400
    new_status = data['status']
    conn = connect_db()
    with conn:
        conn.execute("UPDATE deposits SET status=? WHERE id=? AND user_id=?", (new_status, topup_id, session['user_id']))
    conn.close()
    return jsonify({"message": f"Topup #{topup_id} status updated to {new_status}"}), 200

app.register_blueprint(topup_bp)


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()

    if not user:
        return "المستخدم غير موجود", 404

    username, balance_cents = user
    balance_dollars = balance_cents / 100  # مثال 2.50 دولار

    # تمرير user_id للـ template مع باقي البيانات
    return render_template('dashboard.html', username=username, user_id=user_id, balance=balance_dollars)


@app.route('/register', methods=['GET', 'POST'])
def register():
    message = ''
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password'].strip()
        success, message = register_user(username, email, password)
        if success:
            return redirect(url_for('login'))
    return render_template('register.html', message=message)

@app.route('/login', methods=['GET', 'POST'])
def login():
    message = ''
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        conn = connect_db()
        user = conn.execute(
            "SELECT id, password_hash, salt, is_blocked FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()
        if user:
            user_id, pwd_hash, salt, is_blocked = user
            if verify_password(pwd_hash, salt, password):
                if is_blocked:
                    message = "⚠️ تم حظر حسابك. الرجاء التواصل مع الدعم."
                else:
                    session['user_id'] = user_id
                    return redirect(url_for('dashboard'))
            else:
                message = "اسم المستخدم أو كلمة السر غير صحيحة."
        else:
            message = "اسم المستخدم أو كلمة السر غير صحيحة."
    return render_template('login.html', message=message)




@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/payments')
def payments():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('payments.html', username=username,user_id=user_id ,balance=balance_dollars)

@app.route('/freefire')

def freefire():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('freefire.html', username=username,user_id=user_id ,balance=balance_dollars)





@app.route('/facebook')

def facebook():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('facebook.html', username=username,user_id=user_id ,balance=balance_dollars)


@app.route('/instagram')

def instagram():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('instagram.html', username=username,user_id=user_id ,balance=balance_dollars)


@app.route('/youtube')

def youtube():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('youtube.html', username=username,user_id=user_id ,balance=balance_dollars)


@app.route('/settings')

def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('settings.html', username=username,user_id=user_id ,balance=balance_dollars)








@app.route('/jawaker')

def jawaker():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('jawaker.html', username=username,user_id=user_id ,balance=balance_dollars)
@app.route('/pubg')

def pubg():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('pubg.html', username=username,user_id=user_id ,balance=balance_dollars)




from order import order_bp
app.register_blueprint(order_bp)


@app.route('/cart')

def cat():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('cart.html', username=username,user_id=user_id ,balance=balance_dollars)

@app.route('/admin1')
def admin1():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('admin1.html')
@app.route('/admin')
def admin():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('admin.html')

@app.route('/categories')
def categories():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('categories.html')



@app.route('/all_order')
def all_order():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('all_order.html')

@app.route('/today_accepted')
def today_accepted():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('today_accepted.html')

@app.route("/api/update_order", methods=["POST"])
def update_order():
    data = request.get_json()
    order_id = data.get("id")
    new_status = data.get("status")

    # فقط للتجربة، لا يتم تعديل أي شيء
    print(f"Received update request for order {order_id} to status '{new_status}'")

    # الرد بنجاح افتراضي
    return jsonify({
        "success": True,
        "message": f"تم تسجيل الطلب (افتراضي) لتغيير الحالة إلى {new_status}"
    })
@app.route('/socal')
def socal():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('socal.html', username=username,user_id=user_id ,balance=balance_dollars)
@app.route('/rashaq')
def rashaq():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('rashaq.html', username=username,user_id=user_id ,balance=balance_dollars)


# ==== تصحيح مشكلة BuildError للألعاب ====
@app.route('/game1')
def game1():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('game1.html', username=username,user_id=user_id ,balance=balance_dollars)

@app.route('/balance')
def balance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('balance.html', username=username,user_id=user_id ,balance=balance_dollars)
@app.route('/add')
def add():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = connect_db()
    user = conn.execute("SELECT username, balance_cents FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return "المستخدم غير موجود", 404
    username, balance_cents = user
    balance_dollars = balance_cents / 100  # يصبح 2.50 دولار مثلا
    return render_template('add.html', username=username,user_id=user_id ,balance=balance_dollars)



@app.route('/topups')
def topups():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('topupsContainer.html')
@app.route('/users')
def usersshow():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('users.html')

# ==== API لجلب مجموع أرصدة جميع المستخدمين ====
@app.route('/api/total_balance')
def api_total_balance():
    try:
        conn = connect_db()
        # اجمع كل balance_cents من جدول المستخدمين
        total_cents = conn.execute("SELECT SUM(balance_cents) FROM users").fetchone()[0]
        conn.close()

        if total_cents is None:
            total_cents = 0

        total_dollars = total_cents / 100  # تحويل سنت → دولار
        return jsonify({"total_balance": total_dollars})
    except Exception as e:
        return jsonify({"error": f"حدث خطأ أثناء حساب مجموع الرصيد: {str(e)}"}), 500


# ==== API المستخدمين ====
@app.route('/api/users')
def api_users():
    conn = connect_db()
    users = conn.execute("SELECT id, username, email, balance_cents, total_spent FROM users").fetchall()
    conn.close()

    users_list = [{
        "id": u[0],
        "name": u[1],
        "email": u[2],
        "balance": u[3] / 100,
        "total_spent": (u[4] or 0) / 100
    } for u in users]

    return jsonify({"users": users_list})



@app.route('/api/update_balance', methods=['PUT'])
def update_balance():
    data = request.get_json()
    user_id = data.get("user_id")
    new_balance = data.get("new_balance")
    new_spent = data.get("new_spent")  # 👈 لو جاي من الواجهة لما يعمل سحب

    if user_id is None or new_balance is None:
        return jsonify({"error": "بيانات ناقصة"}), 400

    try:
        conn = connect_db()
        cur = conn.cursor()

        new_balance_cents = int(new_balance * 100)

        if new_spent is not None:
            new_spent_cents = int(new_spent * 100)
            cur.execute(
                "UPDATE users SET balance_cents = ?, total_spent = ? WHERE id = ?",
                (new_balance_cents, new_spent_cents, user_id)
            )
        else:
            cur.execute(
                "UPDATE users SET balance_cents = ? WHERE id = ?",
                (new_balance_cents, user_id)
            )

        conn.commit()
        conn.close()

        return jsonify({"message": "تم تحديث بيانات المستخدم بنجاح", 
                        "new_balance": new_balance,
                        "new_spent": new_spent})
    except Exception as e:
        return jsonify({"error": f"خطأ أثناء تحديث الرصيد: {str(e)}"}), 500
@app.route("/api/block_user", methods=["PUT"])
def block_user():
    data = request.json
    user_id = data.get("user_id")
    block = data.get("block")

    if user_id is None or block is None:
        return jsonify({"error":"Missing parameters"}),400

    try:
        conn = connect_db()
        conn.execute("UPDATE users SET is_blocked=? WHERE id=?", (1 if block else 0, user_id))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "blocked": block})
    except Exception as e:
        return jsonify({"error": str(e)}),500
# ==== بدء التطبيق + إنشاء جدول المستخدمين ====

@app.route('/api/update_user', methods=['PUT'])
def update_user():
    if 'user_id' not in session:
        return jsonify({"error": "not logged in"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400

    new_username = data.get("username", "").strip()
    new_password = data.get("password", "").strip()

    if not new_username and not new_password:
        return jsonify({"error": "no data provided"}), 400

    conn = connect_db()
    user = conn.execute("SELECT id, salt FROM users WHERE id = ?", (session['user_id'],)).fetchone()

    if not user:
        conn.close()
        return jsonify({"error": "user not found"}), 404

    user_id, salt = user
    updates = []
    params = []

    # تحديث اسم المستخدم
    if new_username:
        updates.append("username = ?")
        params.append(new_username)

    # تحديث كلمة المرور
    if new_password:
        new_hash = hash_password(new_password, salt)
        updates.append("password_hash = ?")
        params.append(new_hash)

    if updates:
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        params.append(user_id)
        conn.execute(query, tuple(params))
        conn.commit()

    conn.close()
    return jsonify({"message": "تم تحديث المعلومات بنجاح ✅"})



if __name__ == "__main__":
    conn = connect_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash BLOB NOT NULL,
            salt BLOB NOT NULL,
            balance_cents INTEGER NOT NULL DEFAULT 0,
            total_spent INTEGER NOT NULL DEFAULT 0,   -- 👈 جديد
            is_blocked INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # إضافة العمود لو مش موجود
    try:
        conn.execute("ALTER TABLE users ADD COLUMN total_spent INTEGER NOT NULL DEFAULT 0;")
    except sqlite3.OperationalError:
        pass  # موجود مسبقاً

    try:
        conn.execute("ALTER TABLE users ADD COLUMN is_blocked INTEGER NOT NULL DEFAULT 0;")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()

    if __name__ == "__main__":
        port = int(os.environ.get("PORT", 5000))
        debug_mode = os.environ.get("ENV") != "production"  # false على production
        app.run(host="0.0.0.0", port=port, debug=debug_mode)
