from flask import Flask,render_template,request
import sqlite3
from datetime import date

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('focusshield.db')
    conn.execute( ''' CREATE TABLE IF NOT EXISTS sessions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
          minutes INTEGER,
          points INTEGER,
          session_date TEXT
          )
          ''')

    try:
        conn.execute("ALTER TABLE sessions ADD COLUMN session_date TEXT")
    except sqlite3.OperationalError: pass

    # new account info
    conn.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name  TEXT,
        goal TEXT,
        daily_goal INTEGER,
        reminder TEXT
        )''')

    conn.commit()
    conn.close()
    
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/account", methods=["GET", "POST"])
def account():
    if request.method == "POST":
        name = request.form["name"]
        goal = request.form["goal"]
        daily_goal = request.form["daily_goal"]
        reminder = request.form["reminder"]

        conn = sqlite3.connect("focusshield.db")

        conn.execute(
            """INSERT INTO users (name, goal, daily_goal, reminder)
               VALUES (?, ?, ?, ?)""",
            (name, goal, daily_goal, reminder)
        )

        conn.commit()
        conn.close()

        return render_template("home.html")

    return render_template("account.html")

@app.route("/focus")
def focus():
    return render_template("focus.html")

@app.route("/save_session")
def save_session():
    minutes = request.args.get("minutes")
    points = request.args.get("points")

    if minutes is None or points is None:
        return "Missing session data", 400

    try:
        minutes = int(minutes)
        points = int(points)
    except ValueError:

        return "Invalid session data",400

    
    conn = sqlite3.connect("Focusshield.db")

    conn.execute(""" INSERT INTO sessions (minutes,points,session_date) VALUES (?,?,?) """, (minutes, points,date.today().isoformat()))

    conn.commit()
    conn.close()

    return "session saved!"

@app.route("/sessions")
def sessions():
    conn = sqlite3.connect("focusshield.db")
    conn.execute("DELETE FROM sessions WHERE minutes is NULL OR points IS NULL")
    conn.commit()

    rows = conn.execute("SELECT * FROM sessions").fetchall()
    total_minutes = conn.execute("SELECT SUM(minutes) FROM sessions").fetchone()[0] or 0
    total_points = conn.execute("SELECT SUM(points) FROM sessions").fetchone()[0] or 0

    today = date .today().isoformat()

    result = conn.execute("SELECT SUM(minutes)FROM sessions WHERE session_date = ?",(today,))
    daily_minutes = result.fetchone()[0] or 0

    daily_goal = 60
    goal_percentage = min((daily_minutes / daily_goal) * 100,100)
    
    conn.close()

    return render_template("sessions.html", sessions=rows, total_minutes=total_minutes, total_points=total_points, daily_goal=daily_goal,daily_minutes=daily_goal, goal_percentage=goal_percentage)



@app.route("/daily_minutes")
def daily_minutes():
    conn = sqlite3.connect("focusshield.db")

    today = date.today().isoformat()

    result = conn.execute(
        "SELECT SUM(minutes) FROM sessions WHERE session_date = ?",
        (today,)
    )

    minutes = result.fetchone()[0] or 0

    conn.close()

    return {"minutes": minutes}

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
