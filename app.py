from flask import Flask, render_template, request, jsonify, redirect, session
from textblob import TextBlob
from collections import Counter
import re
import sqlite3
import os
import bcrypt

# 🔥 IMPORTANT (fix for Render)
app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = "secret123"


# ---------------- DATABASE ----------------
DB_PATH = os.path.join(os.getcwd(), "notes.db")

def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password BLOB
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT,
            user TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()


# ---------------- TEST ROUTE ----------------
@app.route('/test')
def test():
    return "App is working"


# ---------------- AUTH ----------------

@app.route('/')
def home():
    if "user" not in session:
        return redirect('/login')
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and bcrypt.checkpw(password.encode(), user[2]):
            session["user"] = username
            return redirect('/')
        else:
            return "Invalid credentials"

    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed)
        )
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('signup.html')


@app.route('/logout')
def logout():
    session.pop("user", None)
    return redirect('/login')


# ---------------- NOTES ----------------

@app.route('/add_note', methods=['POST'])
def add_note():
    if "user" not in session:
        return jsonify({"error": "Not logged in"})

    data = request.get_json()
    content = data.get("text", "")
    user = session["user"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO notes (content, user) VALUES (?, ?)",
        (content, user)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Note added"})


@app.route('/get_notes', methods=['GET'])
def get_notes():
    if "user" not in session:
        return jsonify([])

    user = session["user"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, content FROM notes WHERE user=?",
        (user,)
    )
    notes = cursor.fetchall()
    conn.close()

    return jsonify(notes)


@app.route('/delete_note/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM notes WHERE id=?", (note_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Deleted"})


# ---------------- SUMMARY ----------------

@app.route('/summarize', methods=['POST'])
def summarize():
    data = request.get_json()
    text = data.get("text", "")

    if text.strip() == "":
        return jsonify({"summary": "Please enter some text"})

    blob = TextBlob(text)
    sentences = blob.sentences

    words = re.findall(r'\w+', text.lower())
    word_freq = Counter(words)

    sentence_scores = {}

    for sentence in sentences:
        for word in sentence.words:
            if word.lower() in word_freq:
                sentence_scores[sentence] = sentence_scores.get(sentence, 0) + word_freq[word.lower()]

    top_sentences = sorted(
        sentence_scores,
        key=sentence_scores.get,
        reverse=True
    )[:2]

    summary = " ".join([str(s) for s in top_sentences])

    return jsonify({"summary": summary})


# ---------------- RUN ----------------

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)