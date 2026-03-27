from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import psycopg2.extras
from datetime import datetime, date
import os

app = Flask(__name__)
CORS(app)

# ─── Database Configuration ───────────────────────────────────────────────────
DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     os.getenv("DB_PORT", 5432),
    "database": os.getenv("DB_NAME", "resort_db"),
    "user":     os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "Adityabagde@1"),
}

def get_db():
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    return conn

# ─── Helper ───────────────────────────────────────────────────────────────────
def serialize(row):
    """Convert psycopg2 RealDictRow to plain dict, handling date/datetime."""
    d = dict(row)
    for k, v in d.items():
        if isinstance(v, (date, datetime)):
            d[k] = v.isoformat()
    return d

# ═══════════════════════════════════════════════════════════════════════════════
#  GUESTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/api/guests", methods=["GET"])
def list_guests():
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM guests ORDER BY created_at DESC")
        return jsonify([serialize(r) for r in cur.fetchall()])
    finally:
        conn.close()

@app.route("/api/guests", methods=["POST"])
def create_guest():
    data = request.json
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            INSERT INTO guests (first_name, last_name, email, phone, id_type, id_number, nationality)
            VALUES (%(first_name)s, %(last_name)s, %(email)s, %(phone)s, %(id_type)s, %(id_number)s, %(nationality)s)
            RETURNING *
        """, data)
        conn.commit()
        return jsonify(serialize(cur.fetchone())), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/guests/<int:guest_id>", methods=["PUT"])
def update_guest(guest_id):
    data = request.json
    data["id"] = guest_id
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            UPDATE guests SET first_name=%(first_name)s, last_name=%(last_name)s,
            email=%(email)s, phone=%(phone)s, id_type=%(id_type)s,
            id_number=%(id_number)s, nationality=%(nationality)s
            WHERE id=%(id)s RETURNING *
        """, data)
        conn.commit()
        return jsonify(serialize(cur.fetchone()))
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/guests/<int:guest_id>", methods=["DELETE"])
def delete_guest(guest_id):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM guests WHERE id=%s", (guest_id,))
        conn.commit()
        return jsonify({"message": "Guest deleted"})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

# ═══════════════════════════════════════════════════════════════════════════════
#  ROOMS
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/api/rooms", methods=["GET"])
def list_rooms():
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM rooms ORDER BY room_number")
        return jsonify([serialize(r) for r in cur.fetchall()])
    finally:
        conn.close()

@app.route("/api/rooms", methods=["POST"])
def create_room():
    data = request.json
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            INSERT INTO rooms (room_number, room_type, floor, capacity, price_per_night, amenities, status)
            VALUES (%(room_number)s, %(room_type)s, %(floor)s, %(capacity)s,
                    %(price_per_night)s, %(amenities)s, %(status)s)
            RETURNING *
        """, data)
        conn.commit()
        return jsonify(serialize(cur.fetchone())), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/rooms/<int:room_id>", methods=["PUT"])
def update_room(room_id):
    data = request.json
    data["id"] = room_id
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            UPDATE rooms SET room_number=%(room_number)s, room_type=%(room_type)s,
            floor=%(floor)s, capacity=%(capacity)s, price_per_night=%(price_per_night)s,
            amenities=%(amenities)s, status=%(status)s
            WHERE id=%(id)s RETURNING *
        """, data)
        conn.commit()
        return jsonify(serialize(cur.fetchone()))
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/rooms/<int:room_id>", methods=["DELETE"])
def delete_room(room_id):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM rooms WHERE id=%s", (room_id,))
        conn.commit()
        return jsonify({"message": "Room deleted"})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

# ═══════════════════════════════════════════════════════════════════════════════
#  BOOKINGS
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/api/bookings", methods=["GET"])
def list_bookings():
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            SELECT b.*,
                   g.first_name || ' ' || g.last_name AS guest_name,
                   g.email AS guest_email,
                   r.room_number, r.room_type, r.price_per_night
            FROM bookings b
            JOIN guests g ON b.guest_id = g.id
            JOIN rooms  r ON b.room_id  = r.id
            ORDER BY b.check_in DESC
        """)
        return jsonify([serialize(r) for r in cur.fetchall()])
    finally:
        conn.close()

@app.route("/api/bookings", methods=["POST"])
def create_booking():
    data = request.json
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        # Get room price
        cur.execute("SELECT price_per_night FROM rooms WHERE id=%s", (data["room_id"],))
        room = cur.fetchone()

        if not room:
            return jsonify({"error": "Room not found"}), 404

        # Calculate total
        ci = datetime.strptime(data["check_in"], "%Y-%m-%d").date()
        co = datetime.strptime(data["check_out"], "%Y-%m-%d").date()
        nights = (co - ci).days
        total = float(room["price_per_night"]) * nights

        # ✅ FIXED QUERY (NO MIXED FORMATS)
        cur.execute("""
            INSERT INTO bookings (
                guest_id, room_id, check_in, check_out,
                adults, children, total_amount,
                special_requests, status
            )
            VALUES (
                %(guest_id)s, %(room_id)s, %(check_in)s, %(check_out)s,
                %(adults)s, %(children)s, %(total_amount)s,
                %(special_requests)s, 'confirmed'
            )
            RETURNING *
        """, {**data, "total_amount": total})

        # Update room status
        if ci <= date.today() <= co:
            cur.execute("UPDATE rooms SET status='occupied' WHERE id=%s", (data["room_id"],))

        conn.commit()
        return jsonify(serialize(cur.fetchone())), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400

    finally:
        conn.close()

@app.route("/api/bookings/<int:booking_id>", methods=["PUT"])
def update_booking(booking_id):
    data = request.json
    data["id"] = booking_id
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            UPDATE bookings SET status=%(status)s, special_requests=%(special_requests)s
            WHERE id=%(id)s RETURNING *
        """, data)
        conn.commit()
        return jsonify(serialize(cur.fetchone()))
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/bookings/<int:booking_id>", methods=["DELETE"])
def delete_booking(booking_id):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM bookings WHERE id=%s", (booking_id,))
        conn.commit()
        return jsonify({"message": "Booking deleted"})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

# ═══════════════════════════════════════════════════════════════════════════════
#  STAFF
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/api/staff", methods=["GET"])
def list_staff():
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM staff ORDER BY created_at DESC")
        return jsonify([serialize(r) for r in cur.fetchall()])
    finally:
        conn.close()

@app.route("/api/staff", methods=["POST"])
def create_staff():
    data = request.json
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            INSERT INTO staff (first_name, last_name, email, phone, department, position, salary, hire_date, status)
            VALUES (%(first_name)s, %(last_name)s, %(email)s, %(phone)s,
                    %(department)s, %(position)s, %(salary)s, %(hire_date)s, %(status)s)
            RETURNING *
        """, data)
        conn.commit()
        return jsonify(serialize(cur.fetchone())), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/staff/<int:staff_id>", methods=["PUT"])
def update_staff(staff_id):
    data = request.json
    data["id"] = staff_id
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            UPDATE staff SET first_name=%(first_name)s, last_name=%(last_name)s,
            email=%(email)s, phone=%(phone)s, department=%(department)s,
            position=%(position)s, salary=%(salary)s, hire_date=%(hire_date)s, status=%(status)s
            WHERE id=%(id)s RETURNING *
        """, data)
        conn.commit()
        return jsonify(serialize(cur.fetchone()))
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/staff/<int:staff_id>", methods=["DELETE"])
def delete_staff(staff_id):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM staff WHERE id=%s", (staff_id,))
        conn.commit()
        return jsonify({"message": "Staff deleted"})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

# ═══════════════════════════════════════════════════════════════════════════════
#  DASHBOARD STATS
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/api/dashboard", methods=["GET"])
def dashboard():
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        today = date.today().isoformat()

        cur.execute("SELECT COUNT(*) AS total FROM rooms")
        total_rooms = cur.fetchone()["total"]

        cur.execute("SELECT COUNT(*) AS cnt FROM rooms WHERE status='available'")
        available = cur.fetchone()["cnt"]

        cur.execute("SELECT COUNT(*) AS cnt FROM rooms WHERE status='occupied'")
        occupied = cur.fetchone()["cnt"]

        cur.execute("SELECT COUNT(*) AS cnt FROM guests")
        total_guests = cur.fetchone()["cnt"]

        cur.execute("""
            SELECT COUNT(*) AS cnt FROM bookings
            WHERE status='confirmed' AND check_in <= %s AND check_out >= %s
        """, (today, today))
        active_bookings = cur.fetchone()["cnt"]

        cur.execute("""
            SELECT COALESCE(SUM(total_amount), 0) AS rev FROM bookings
            WHERE status='confirmed'
              AND EXTRACT(MONTH FROM check_in) = EXTRACT(MONTH FROM CURRENT_DATE)
              AND EXTRACT(YEAR  FROM check_in) = EXTRACT(YEAR  FROM CURRENT_DATE)
        """)
        monthly_revenue = cur.fetchone()["rev"]

        cur.execute("SELECT COUNT(*) AS cnt FROM staff WHERE status='active'")
        active_staff = cur.fetchone()["cnt"]

        cur.execute("""
            SELECT b.id, g.first_name||' '||g.last_name AS guest_name,
                   r.room_number, b.check_in, b.check_out, b.total_amount, b.status
            FROM bookings b
            JOIN guests g ON b.guest_id=g.id
            JOIN rooms  r ON b.room_id=r.id
            ORDER BY b.created_at DESC LIMIT 5
        """)
        recent_bookings = [serialize(r) for r in cur.fetchall()]

        return jsonify({
            "total_rooms": total_rooms,
            "available_rooms": available,
            "occupied_rooms": occupied,
            "total_guests": total_guests,
            "active_bookings": active_bookings,
            "monthly_revenue": float(monthly_revenue),
            "active_staff": active_staff,
            "occupancy_rate": round((occupied / total_rooms * 100) if total_rooms else 0, 1),
            "recent_bookings": recent_bookings,
        })
    finally:
        conn.close()

# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)