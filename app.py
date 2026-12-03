
import os
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)
from flask_wtf.csrf import CSRFProtect

from database import initialize_db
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

# Admin dashboard
@app.route("/admin")
@admin_required
def admin_dashboard():
    return render_template("admin.html")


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

            flash("You are now logged in.")
            return redirect(url_for("home"))

        flash("Invalid username or password.")

    return render_template("login.html")





# User logout
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
