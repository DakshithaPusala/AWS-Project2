
from flask import Flask, render_template, request, redirect, url_for, send_file, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "some_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return redirect(url_for("register"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        email = request.form["email"]
        address = request.form["address"]

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO users (username, password, firstname, lastname, email, address)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (username, password, firstname, lastname, email, address))
        conn.commit()
        conn.close()
        return redirect(url_for("profile", username=username))
    return render_template("register.html")

@app.route("/profile/<username>", methods=["GET", "POST"])
def profile(username):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()

    word_count = None
    if request.method == "POST":
        file = request.files.get("limerick")
        if file and file.filename:
            filepath = os.path.join(UPLOAD_FOLDER, "Limerick.txt")
            file.save(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
                word_count = len(text.split())
            return render_template("profile.html", user=user, word_count=word_count, download=True)
        else:
            flash("Please upload Limerick.txt")
    return render_template("profile.html", user=user, word_count=word_count, download=False)

@app.route("/download_limerick")
def download_limerick():
    filepath = os.path.join(UPLOAD_FOLDER, "Limerick.txt")
    return send_file(filepath, as_attachment=True)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            return redirect(url_for("profile", username=username))
        else:
            flash("Invalid credentials")
    return render_template("login.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug = True)
