import os
import sqlite3
from datetime import datetime
from flask import Flask, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import apology, login_required, password_check, send_notification_email


# -------------------- APP CONFIG --------------------

app = Flask(__name__)
app.config["DEBUG"] = True
app.config["SECRET_KEY"] = "supersecretkey"

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)


# -------------------- DATABASE --------------------

conn = sqlite3.connect("database.db", check_same_thread=False)
db = conn.cursor()

# Users table
db.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# Colleges table (Added STATE column)
db.execute("""
CREATE TABLE IF NOT EXISTS colleges(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cutoff INTEGER,
    institute TEXT,
    branch TEXT,
    exam TEXT,
    state TEXT
)
""")

conn.commit()

print("Database connected successfully.")


# -------------------- HOME --------------------

@app.route("/")
def index():
    return render_template("index.html")


# -------------------- FAQ --------------------

@app.route("/faqs")
def faqs():
    return render_template("faqs.html")


# -------------------- REGISTER --------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not name or not email or not password or not confirmation:
            return apology("All fields required")

        if not password_check(password):
            return apology("Password must contain uppercase, lowercase and number")

        if password != confirmation:
            return apology("Passwords do not match")

        db.execute("SELECT * FROM users WHERE name = ?", (name,))
        if db.fetchone():
            return apology("Username already exists")

        hashed_password = generate_password_hash(password, method="pbkdf2:sha256")

        db.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password),
        )
        conn.commit()

        return redirect("/login")

    return render_template("register.html")


# -------------------- LOGIN --------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    session.clear()

    if request.method == "POST":

        name = request.form.get("name")
        password = request.form.get("password")

        if not name or not password:
            return apology("Must provide username and password")

        db.execute("SELECT * FROM users WHERE name = ?", (name,))
        user = db.fetchone()

        if user is None:
            return apology("User not found")

        if not check_password_hash(user[3], password):
            return apology("Invalid password")

        session["user_id"] = user[0]

        return redirect("/details")

    return render_template("login.html")


# -------------------- DETAILS --------------------

@app.route("/details", methods=["GET", "POST"])
@login_required
def details():

    if request.method == "POST":

        cet = request.form.get("cet")
        jee = request.form.get("jee")

        if not cet and not jee:
            return apology("At least one marks required")

        session["cet"] = cet
        session["jee"] = jee

        return redirect("/suggestions")

    return render_template("details.html")


# -------------------- SUGGESTIONS (STATE SEARCH) --------------------

@app.route("/suggestions", methods=["GET", "POST"])
@login_required
def suggestions():

    state = request.form.get("state")

    if state:
        db.execute("SELECT * FROM colleges WHERE state LIKE ?", ('%' + state + '%',))
    else:
        db.execute("SELECT * FROM colleges")

    clg_list = db.fetchall()

    return render_template("suggestions.html", clg_list=clg_list)


# -------------------- LOGOUT --------------------

@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect("/")


# -------------------- RUN --------------------

if __name__ == "__main__":
    app.run(debug=True)