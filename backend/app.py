import sys
import os
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, session
from datetime import datetime, timedelta

# --------------------------------------------------
# BASE DIRECTORY
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from nlp.ml_predict import predict_intent

# --------------------------------------------------
# FLASK APP
# --------------------------------------------------
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "frontend", "templates"),
    static_folder=os.path.join(BASE_DIR, "frontend", "static")
)

app.secret_key = "ai_railway_secret_key"
DB_PATH = os.path.join(BASE_DIR, "database", "railway.db")

# --------------------------------------------------
# CITY NORMALIZATION
# --------------------------------------------------
CITY_ALIASES = {
    "vizag": "visakhapatnam",
    "viza": "visakhapatnam",
    "vizagapatnam": "visakhapatnam",
    "newdelhi": "new delhi",
    "delhi": "new delhi"
}

def normalize_city(city):
    return CITY_ALIASES.get(city.lower(), city.lower())

# --------------------------------------------------
# DATABASE HELPERS
# --------------------------------------------------

def get_db():
    return sqlite3.connect(DB_PATH)

def check_user(username, password):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cur.fetchone()
    conn.close()
    return user

def user_exists(username):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username=?", (username,))
    row = cur.fetchone()
    conn.close()
    return row

def create_user(username, password):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()

def get_trains_between(source, destination):
    source = normalize_city(source)
    destination = normalize_city(destination)

    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT train_no, train_name, departure_time, arrival_time, classes
        FROM train_details
        WHERE LOWER(source)=?
        AND LOWER(destination) LIKE ?
        ORDER BY departure_time ASC
    """, (source, f"%{destination}%"))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_train_by_number_or_name(value):
    if not value:
        return None
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT train_no, train_name, base_fare, classes
        FROM train_details
        WHERE train_no=?
        OR LOWER(train_name) LIKE ?
    """, (value, f"%{value.lower()}%"))
    row = cur.fetchone()
    conn.close()
    return row

def get_seat_availability(train_no):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT class, available_seats
        FROM seat_availability
        WHERE train_no=?
    """, (train_no,))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_pnr_details(pnr):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM pnr_details WHERE pnr=?", (pnr,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    keys = [
        "pnr", "train_no", "train_name", "source", "destination",
        "journey_date", "departure_time", "arrival_time",
        "platform_no", "coach", "seat_no", "status"
    ]
    return dict(zip(keys, row))

# --------------------------------------------------
# SMART ROUTE EXTRACTOR (NEW)
# --------------------------------------------------

def extract_route(message):
    words = message.lower().split()

    if "from" in words and "to" in words:
        return words[words.index("from")+1], words[words.index("to")+1]

    if "between" in words and "and" in words:
        return words[words.index("between")+1], words[words.index("and")+1]

    if "to" in words:
        idx = words.index("to")
        if idx > 0 and idx+1 < len(words):
            return words[idx-1], words[idx+1]

    return None, None

# --------------------------------------------------
# AI FALLBACK (LAST RESORT ONLY)
# --------------------------------------------------

def ai_fallback_response(msg):
    return (
        "🤖 I’m here to help with railway enquiries.<br><br>"
        "Try asking:<br>"
        "🚆 Show trains from Hyderabad to Delhi<br>"
        "💺 Seat availability for 12727<br>"
        "🎫 Fare for 12727 3A<br>"
        "📋 PNR status 1234567890"
    )

# --------------------------------------------------
# ROUTES
# --------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect("/chatbot")

    if request.method == "POST":
        if check_user(request.form["username"], request.form["password"]):
            session["user"] = request.form["username"]
            return redirect("/chatbot")
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        if user_exists(request.form["username"]):
            return render_template("register.html", error="User exists")
        create_user(request.form["username"], request.form["password"])
        return redirect("/")
    return render_template("register.html")

@app.route("/chatbot")
def chatbot():
    if "user" not in session:
        return redirect("/")
    return render_template("index.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# --------------------------------------------------
# CHAT API (FINAL)
# --------------------------------------------------

@app.route("/chat", methods=["POST"])
def chat():
    reply = None

    try:
        if "user" not in session:
            return jsonify({"reply": "Unauthorized"})

        msg = request.json.get("message", "").lower().strip()
        intent = predict_intent(msg)

        # DATE HANDLING
        if "today" in msg or "tomorrow" in msg:
            date = datetime.now().date()
            if "tomorrow" in msg:
                date += timedelta(days=1)
            return jsonify({"reply": f"📅 Trains on <b>{date}</b><br>👉 Try: Show trains from Hyderabad to Delhi"})

        # GREETING
        if intent == "greeting" or msg in ["hi", "hello", "hey", "what can you do"]:
            reply = (
                "👋 <b>Welcome to AI Railway Assistant</b><br><br>"
                "🚆 Train Schedule<br>"
                "💺 Seat Availability<br>"
                "🎫 Fare Details<br>"
                "📋 PNR Status"
            )

        # TRAIN SCHEDULE
        elif intent == "train_schedule":
            src, dst = extract_route(msg)
            if src and dst:
                trains = get_trains_between(src, dst)
                if trains:
                    reply = "<b>🚆 Available Trains</b><br><br>"
                    for i,t in enumerate(trains,1):
                        reply += (
                            f"<div class='train-card'>"
                            f"<b>{i}. {t[1]} ({t[0]})</b><br>"
                            f"⏰ {t[2]} → {t[3]}<br>"
                            f"🪑 {t[4]}</div><br>"
                        )
                else:
                    reply = f"❌ No trains found from {src.title()} to {dst.title()}."

        # SEAT AVAILABILITY
        elif "seat" in msg:
            train_no = next((w for w in msg.split() if w.isdigit()), None)
            train_name = msg.replace("seat","").replace("availability","").strip()
            train = get_train_by_number_or_name(train_no if train_no else train_name)

            if train:
                no,name,_,_ = train
                seats = get_seat_availability(no)
                reply = f"<b>💺 Seat Availability – {name}</b><br><br>"
                for cls,c in seats:
                    status = "Available ✅" if c>20 else "Limited ⚠️" if c>0 else "Waitlist ❌"
                    reply += f"{cls}: {c} seats ({status})<br>"

        # FARE
        elif "fare" in msg:
            train_no = next((w for w in msg.split() if w.isdigit()), None)
            cls = next((c.upper() for c in ["sl","3a","2a","1a"] if c in msg), None)
            train_name = msg.replace("fare","").replace(cls or "","").strip()
            train = get_train_by_number_or_name(train_no if train_no else train_name)

            if train and cls:
                no,name,base,_ = train
                fare = int(base * {"SL":1,"3A":1.6,"2A":2.2,"1A":3}[cls])
                reply = f"🎫 <b>{name}</b> ({no})<br>🪑 {cls}<br>💰 ₹{fare}"

        # PNR
        elif "pnr" in msg:
            pnr = "".join(filter(str.isdigit,msg))
            if len(pnr)==10:
                d = get_pnr_details(pnr)
                if d:
                    reply = (
                        f"📋 PNR {pnr}<br>"
                        f"🚆 {d['train_name']} ({d['train_no']})<br>"
                        f"{d['source']} → {d['destination']}<br>"
                        f"⏰ {d['departure_time']} → {d['arrival_time']}<br>"
                        f"🛤 Platform {d['platform_no']}<br>"
                        f"💺 {d['coach']} / {d['seat_no']}<br>"
                        f"Status: {d['status']}"
                    )
                else:
                    reply = f"❌ No details found for PNR {pnr}"

        # FINAL FALLBACK
        if not reply:
            reply = ai_fallback_response(msg)

        return jsonify({"reply": reply})

    except Exception:
        return jsonify({"reply": "⚠️ Temporary issue. Please try again."})

# --------------------------------------------------
# MAIN
# --------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
