from flask import Flask, request, jsonify, render_template, redirect, url_for
import db

app = Flask(__name__)

# vytvoř DB (pokud ještě neexistuje)
db.init_db()

# ---------------- Web UI ----------------
@app.get("/")
def index():
    users = db.list_users()
    # fallback: když není žádný user, založíme "default"
    if not users:
        db.add_user("default")
        users = db.list_users()

    user_id = request.args.get("user_id", users[0]["id"])
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        user_id = users[0]["id"]

    show = request.args.get("show", "open")  # open|done|all
    only_done = (show == "done")
    tasks = db.list_tasks(user_id=user_id, only_done=only_done)
    if show == "open":
        tasks = [t for t in tasks if not t["done"]]

    return render_template("index.html", users=users, tasks=tasks, selected_user_id=user_id, show=show)


@app.post("/tasks")
def create_task():
    user_id = int(request.form["user_id"])
    title = request.form["title"].strip()
    description = request.form.get("description") or None
    due_date = request.form.get("due_date") or None
    if title:
        db.add_task(user_id, title, description, due_date)
    return redirect(url_for("index", user_id=user_id))


@app.post("/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    db.toggle_task(task_id)
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    db.delete_task(task_id)
    return redirect(url_for("index"))


# ---------------- REST API ----------------
@app.get("/api/users")
def api_users():
    return jsonify(db.list_users())


@app.get("/api/tasks")
def api_tasks():
    # /api/tasks?user_id=1&show=open
    user_id = request.args.get("user_id")
    user_id = int(user_id) if user_id else None
    show = request.args.get("show", "all")
    tasks = db.list_tasks(user_id=user_id, only_done=(show == "done"))
    if show == "open":
        tasks = [t for t in tasks if not t["done"]]
    return jsonify(tasks)


@app.post("/api/tasks")
def api_create_task():
    payload = request.get_json(force=True, silent=True) or {}
    missing = [k for k in ("user_id", "title") if not payload.get(k)]
    if missing:
        return jsonify({"error": f"Missing: {', '.join(missing)}"}), 400
    db.add_task(
        int(payload["user_id"]),
        payload["title"].strip(),
        payload.get("description"),
        payload.get("due_date"),
    )
    return jsonify({"ok": True}), 201


@app.put("/api/tasks/<int:task_id>")
def api_update_task(task_id):
    payload = request.get_json(force=True, silent=True) or {}
    # jednoduchý update – jen toggle done, nebo změna title/description/due_date
    if "done" in payload:
        db.toggle_task(task_id)
    if "title" in payload or "description" in payload or "due_date" in payload:
        # pro jednoduchost: smažeme a znovu vložíme by nebylo správně; necháme to jen u toggle v MVP
        return jsonify({"error": "Update fields (title/description/due_date) nejsou v MVP implementovány"}), 400
    return jsonify({"ok": True})


@app.delete("/api/tasks/<int:task_id>")
def api_delete_task(task_id):
    db.delete_task(task_id)
    return jsonify({"deleted": True})


if __name__ == "__main__":
    app.run(debug=True)
