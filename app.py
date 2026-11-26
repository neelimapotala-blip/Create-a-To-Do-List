from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = Path(__file__).with_name("todo.db")

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

@app.route("/")
def index():
    status = request.args.get("status", "all")
    sql = "SELECT * FROM tasks"
    if status == "active": sql += " WHERE completed=0"
    elif status == "completed": sql += " WHERE completed=1"
    sql += " ORDER BY completed ASC, id DESC"
    with connect() as db:
        tasks = db.execute(sql).fetchall()
        counts = db.execute("""SELECT COUNT(*) total,
            SUM(completed=0) active, SUM(completed=1) completed FROM tasks""").fetchone()
    return render_template("index.html", tasks=tasks, counts=counts, status=status)

@app.post("/add")
def add():
    title = request.form.get("title", "").strip()
    if not title or len(title) > 120:
        flash("Enter a task (up to 120 characters).", "error")
    else:
        with connect() as db:
            db.execute("INSERT INTO tasks(title) VALUES(?)", (title,))
        flash("Task added!", "success")
    return redirect(url_for("index"))

@app.post("/toggle/<int:task_id>")
def toggle(task_id):
    with connect() as db:
        db.execute("UPDATE tasks SET completed=1-completed WHERE id=?", (task_id,))
    return redirect(url_for("index", status=request.form.get("status", "all")))

@app.post("/delete/<int:task_id>")
def delete(task_id):
    with connect() as db:
        db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    return redirect(url_for("index", status=request.form.get("status", "all")))

@app.post("/clear-completed")
def clear_completed():
    with connect() as db:
        db.execute("DELETE FROM tasks WHERE completed=1")
    flash("Completed tasks cleared.", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
