from flask import Flask, render_template, request, redirect, session
import sqlite3
import re
import random
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    return sqlite3.connect("database.db")

with get_db() as conn:
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, user_id INTEGER, content TEXT)")

@app.route("/")
def home():
    return redirect("/login")

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if len(password) < 8:
            return "Password must be at least 8 characters"
        if not re.search(r"[A-Z]", password):
            return "Password must contain uppercase"
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            return "Password must contain special char"

        hashed = generate_password_hash(password)
        conn = get_db()

        existing = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if existing:
            return "User already exists"

        conn.execute("INSERT INTO users (username,password) VALUES (?,?)",(username,hashed))
        conn.commit()
        return redirect("/login")

    return render_template("signup.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect("/dashboard")
        return "Invalid credentials"

    return render_template("login.html")

@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    if request.method == "POST":
        note = request.form["note"]
        conn.execute("INSERT INTO notes (user_id,content) VALUES (?,?)",(session["user_id"],note))
        conn.commit()

    notes = conn.execute("SELECT content FROM notes WHERE user_id=?", (session["user_id"],)).fetchall()

    # 🎯 motivational quotes
    quotes = [
        "Believe in yourself!",
        "Push your limits every day.",
        "Success is built on consistency.",
        "Stay positive, work hard.",
        "Your only limit is you."
    ]

    quote = random.choice(quotes)

    return render_template("dashboard.html", 
                           notes=notes, 
                           username=session["username"], 
                           quote=quote)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)
