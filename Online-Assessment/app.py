from flask import Flask, render_template, request, redirect, session
import sqlite3, os, random

app = Flask(__name__)
app.secret_key = "exam_secret_key"

# DATABASE CONNECTION
def get_db():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    return sqlite3.connect(os.path.join(BASE_DIR, "database.db"))

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
        user = cur.fetchone()
        print("USER FETCHED:", user)

        if user:
            session["user_id"] = user[0]
            session["role"] = user[3]
            session["username"] = username
            return redirect("/instructions")
        else:
            return "Invalid Login ❌"

    return render_template("login.html")

# ---------------- INSTRUCTIONS ----------------
@app.route("/instructions")
def instructions():
    if "user_id" not in session:
        return redirect("/")
    return render_template("instructions.html")

# ---------------- EXAM ----------------
@app.route("/exam", methods=["GET","POST"])
def exam():
    if "user_id" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    # one-time attempt check
    cur.execute("SELECT * FROM results WHERE user_id=?", (session["user_id"],))
    if cur.fetchone():
        return "You already attempted the exam."

    if request.method == "POST":
        score = 0
        cur.execute("SELECT id, correct FROM questions")
        answers = cur.fetchall()
        for q in answers:
            if request.form.get(str(q[0])) == q[1]:
                score += 1

        total = len(answers)
        percentage = (score / total) * 100
        status = "Pass" if percentage >= 50 else "Fail"

        cur.execute(
            "INSERT INTO results(user_id, score, percentage, status) VALUES (?,?,?,?)",
            (session["user_id"], score, percentage, status)
        )
        db.commit()

        return redirect("/result")

    # GET method → show questions
    cur.execute("SELECT * FROM questions")
    questions = cur.fetchall()
    random.shuffle(questions)
    return render_template("exam.html", questions=questions)

# ---------------- RESULT ----------------
@app.route("/result")
def result():
    if "user_id" not in session:
        return redirect("/")
    db = get_db()
    cur = db.cursor()
    cur.execute(
        "SELECT score, percentage, status FROM results WHERE user_id=? ORDER BY id DESC LIMIT 1",
        (session["user_id"],)
    )
    data = cur.fetchone()
    return render_template("result.html", data=data)

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)