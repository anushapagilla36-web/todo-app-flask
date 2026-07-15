from flask import (
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from extensions import db
from models import User, Task
from routes import main


# -----------------------------
# Home
# -----------------------------
@main.route("/")
def home():
    return redirect(url_for("main.login"))


# -----------------------------
# Register
# -----------------------------
@main.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        if User.query.filter_by(email=email).first():
            flash("Email already registered!", "danger")
            return redirect(url_for("main.register"))

        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password)
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration Successful! Please Login.", "success")

        return redirect(url_for("main.login"))

    return render_template("register.html")


# -----------------------------
# Login
# -----------------------------
@main.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            login_user(user)

            return redirect(url_for("main.dashboard"))

        flash("Invalid Email or Password", "danger")

    return render_template("login.html")


# -----------------------------
# Dashboard
# -----------------------------
@main.route("/dashboard")
@login_required
def dashboard():

    tasks = Task.query.filter_by(user_id=current_user.id).all()

    total_tasks = len(tasks)

    completed_tasks = Task.query.filter_by(
        user_id=current_user.id,
        completed=True
    ).count()

    pending_tasks = total_tasks - completed_tasks

    return render_template(
        "dashboard.html",
        tasks=tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks
    )
# -----------------------------
# Add Task
# -----------------------------
@main.route("/add-task", methods=["POST"])
@login_required
def add_task():

    title = request.form["title"]
    category = request.form["category"]
    priority = request.form["priority"]
    due_date = request.form["due_date"]

    task = Task(
        title=title,
        category=category,
        priority=priority,
        due_date=due_date,
        user_id=current_user.id
    )

    db.session.add(task)
    db.session.commit()

    flash("Task added successfully!", "success")

    return redirect(url_for("main.dashboard"))
# -----------------------------
# Logout
# -----------------------------
@main.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Logged out successfully.", "success")

    return redirect(url_for("main.login"))
# -----------------------------
# Complete Task
# -----------------------------
@main.route("/complete/<int:id>")
@login_required
def complete_task(id):

    task = Task.query.get_or_404(id)

    if task.user_id != current_user.id:
        flash("Unauthorized!", "danger")
        return redirect(url_for("main.dashboard"))

    task.completed = not task.completed

    db.session.commit()

    flash("Task updated successfully!", "success")

    return redirect(url_for("main.dashboard"))
# -----------------------------
# Delete Task
# -----------------------------
@main.route("/delete/<int:id>")
@login_required
def delete_task(id):

    task = Task.query.get_or_404(id)

    if task.user_id != current_user.id:
        flash("Unauthorized!", "danger")
        return redirect(url_for("main.dashboard"))

    db.session.delete(task)

    db.session.commit()

    flash("Task deleted successfully!", "success")

    return redirect(url_for("main.dashboard"))
# -----------------------------
# Edit Task
# -----------------------------
@main.route("/edit/<int:id>")
@login_required
def edit_task(id):

    flash("Edit feature will be added next.", "info")

    return redirect(url_for("main.dashboard"))