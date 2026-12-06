
import os
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    abort
)
from flask_wtf.csrf import CSRFProtect

from database import initialize_db, get_db_connection
from auth import (
    register_user,
    get_user_by_username,
    verify_password
)


app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY environment variable is not configured.")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("APP_ENV") == "production"
)

csrf = CSRFProtect(app)

initialize_db()


# Authentication protection
def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.")
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# Admin role protection
def admin_required(route_function):
    @wraps(route_function)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Access denied. Admin privileges required.")
            return redirect(url_for("home"))

        return route_function(*args, **kwargs)

    return wrapper


# Record security-relevant activity
def log_action(user_id, action, details):
    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO audit_logs (user_id, action, details)
            VALUES (?, ?, ?)
            """,
            (user_id, action, details)
        )
        connection.commit()
    finally:
        connection.close()


# Retrieve a task only when the current account has permission
def get_accessible_task(task_id):
    connection = get_db_connection()

    try:
        if session.get("role") == "admin":
            task = connection.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()
        else:
            task = connection.execute(
                """
                SELECT * FROM tasks
                WHERE id = ? AND user_id = ?
                """,
                (task_id, session["user_id"])
            ).fetchone()

        return task

    finally:
        connection.close()


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# User registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if len(username) < 3 or len(username) > 30:
            flash("Username must be between 3 and 30 characters.")
            return redirect(url_for("register"))

        if len(password) < 12:
            flash("Password must contain at least 12 characters.")
            return redirect(url_for("register"))

        if register_user(username, password):
            flash("Registration successful. Please log in.")
            return redirect(url_for("login"))

        flash("Registration could not be completed. Try another username.")
        return redirect(url_for("register"))

    return render_template("register.html")


# User login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_user_by_username(username)

        if user and verify_password(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            log_action(user["id"], "login", "Successful login")

            flash("You are now logged in.")
            return redirect(url_for("home"))

        flash("Invalid username or password.")

    return render_template("login.html")


# View tasks
@app.route("/tasks")
@login_required
def tasks():
    connection = get_db_connection()

    try:
        if session.get("role") == "admin":
            task_list = connection.execute(
                """
                SELECT tasks.*, users.username
                FROM tasks
                JOIN users ON tasks.user_id = users.id
                ORDER BY tasks.created_at DESC
                """
            ).fetchall()
        else:
            task_list = connection.execute(
                """
                SELECT * FROM tasks
                WHERE user_id = ?
                ORDER BY created_at DESC
                """,
                (session["user_id"],)
            ).fetchall()

    finally:
        connection.close()

    return render_template("tasks.html", tasks=task_list)


# Create a task
@app.route("/tasks/new", methods=["GET", "POST"])
@login_required
def create_task():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        if not title or len(title) > 100:
            flash("Task title is required and must be under 100 characters.")
            return redirect(url_for("create_task"))

        if len(description) > 1000:
            flash("Description must be under 1000 characters.")
            return redirect(url_for("create_task"))

        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO tasks (title, description, user_id)
                VALUES (?, ?, ?)
                """,
                (title, description, session["user_id"])
            )
            connection.commit()
        finally:
            connection.close()

        log_action(
            session["user_id"],
            "create_task",
            "Created a task"
        )

        flash("Task created successfully.")
        return redirect(url_for("tasks"))

    return render_template("task_form.html", task=None)


# Edit a task
@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    task = get_accessible_task(task_id)

    if task is None:
        abort(404)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "Pending")

        if not title or len(title) > 100:
            flash("Task title is required and must be under 100 characters.")
            return redirect(url_for("edit_task", task_id=task_id))

        if len(description) > 1000:
            flash("Description must be under 1000 characters.")
            return redirect(url_for("edit_task", task_id=task_id))

        if status not in ("Pending", "Completed"):
            abort(400)

        connection = get_db_connection()

        try:
            if session.get("role") == "admin":
                connection.execute(
                    """
                    UPDATE tasks
                    SET title = ?, description = ?, status = ?
                    WHERE id = ?
                    """,
                    (title, description, status, task_id)
                )
            else:
                connection.execute(
                    """
                    UPDATE tasks
                    SET title = ?, description = ?, status = ?
                    WHERE id = ? AND user_id = ?
                    """,
                    (title, description, status, task_id, session["user_id"])
                )

            connection.commit()
        finally:
            connection.close()

        log_action(
            session["user_id"],
            "edit_task",
            "Edited a task"
        )

        flash("Task updated successfully.")
        return redirect(url_for("tasks"))

    return render_template("task_form.html", task=task)


# Delete a task
@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = get_accessible_task(task_id)

    if task is None:
        abort(404)

    connection = get_db_connection()

    try:
        if session.get("role") == "admin":
            connection.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,)
            )
        else:
            connection.execute(
                """
                DELETE FROM tasks
                WHERE id = ? AND user_id = ?
                """,
                (task_id, session["user_id"])
            )

        connection.commit()
    finally:
        connection.close()

    log_action(
        session["user_id"],
        "delete_task",
        "Deleted a task"
    )

    flash("Task deleted successfully.")
    return redirect(url_for("tasks"))


# Admin dashboard
@app.route("/admin")
@admin_required
def admin_dashboard():
    connection = get_db_connection()

    try:
        task_list = connection.execute(
            """
            SELECT tasks.*, users.username
            FROM tasks
            JOIN users ON tasks.user_id = users.id
            ORDER BY tasks.created_at DESC
            """
        ).fetchall()
    finally:
        connection.close()

    return render_template("admin.html", tasks=task_list)


# Logout
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    user_id = session["user_id"]

    log_action(user_id, "logout", "User logged out")

    session.clear()
    flash("You have been logged out.")

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=False)
