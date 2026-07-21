from flask import send_file
from reportlab.pdfgen import canvas
from openpyxl import Workbook
import io
from datetime import datetime, date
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

        print("Email:", email)

        user = User.query.filter_by(email=email).first()

        print("User:", user)

        if user:
            print("Stored Password:", user.password)
            print("Password Match:", check_password_hash(user.password, password))

        if user and check_password_hash(user.password, password):
            login_user(user)
            print("Login Success")
            return redirect(url_for("main.dashboard"))

        print("Login Failed")
        flash("Invalid Email or Password", "danger")

    return render_template("login.html")


# -----------------------------
# Dashboard
# -----------------------------
@main.route("/dashboard")
@login_required
def dashboard():

    search = request.args.get("search", "")
    category = request.args.get("category", "")
    priority = request.args.get("priority", "")
    sort = request.args.get("sort", "")

    query = Task.query.filter_by(user_id=current_user.id)

    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))

    if category:
        query = query.filter_by(category=category)

    if priority:
        query = query.filter_by(priority=priority)

    # Sorting
    if sort == "newest":
        query = query.order_by(Task.id.desc())

    elif sort == "oldest":
        query = query.order_by(Task.id.asc())

    elif sort == "due":
        query = query.order_by(Task.due_date.asc())

    elif sort == "high":
        query = query.order_by(Task.priority.desc())

    tasks = query.all()

    total_tasks = len(tasks)

    completed_tasks = len([t for t in tasks if t.completed])

    pending_tasks = total_tasks - completed_tasks

    progress = 0
    if total_tasks > 0:
        progress = int((completed_tasks / total_tasks) * 100)
    work = Task.query.filter_by(
    user_id=current_user.id,
    category="Work"
    ).count()

    study = Task.query.filter_by(
    user_id=current_user.id,
    category="Study"
    ).count()

    personal = Task.query.filter_by(
    user_id=current_user.id,
    category="Personal"
    ).count()

    shopping = Task.query.filter_by(
    user_id=current_user.id,
    category="Shopping"
    ).count()
    return render_template(
        "dashboard.html",
        tasks=tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        progress=progress,
        today=date.today(),
        search=search,
        category=category,
        priority=priority,
        sort=sort,
        work=work,
        study=study,
        personal=personal,
        shopping=shopping,
    ) 
# -----------------------------
# Add Task
# -----------------------------
@main.route("/add_task", methods=["POST"])
@login_required
def add_task():

    title = request.form["title"]
    category = request.form["category"]
    priority = request.form["priority"]

    due_date = request.form.get("due_date")

    if due_date:
        due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
    else:
        due_date = None

    task = Task(
        title=title,
        category=category,
        priority=priority,
        due_date=due_date,
        user_id=current_user.id
    )

    db.session.add(task)
    db.session.commit()

    flash("Task Added Successfully!", "success")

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
@main.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_task(id):

    task = Task.query.get_or_404(id)

    if request.method == "POST":

        task.title = request.form["title"]
        task.category = request.form["category"]
        task.priority = request.form["priority"]

        db.session.commit()

        flash("Task Updated Successfully!", "success")

        return redirect(url_for("main.dashboard"))

    return render_template(
        "edit_task.html",
        task=task
    )
@main.route("/export/pdf")
@login_required
def export_pdf():

    tasks = Task.query.filter_by(user_id=current_user.id).all()

    buffer = io.BytesIO()

    pdf = canvas.Canvas(buffer)

    pdf.setTitle("My Tasks")

    y = 800

    pdf.setFont("Helvetica-Bold",16)
    pdf.drawString(200,820,"My To-Do Tasks")

    pdf.setFont("Helvetica",11)

    for task in tasks:

        pdf.drawString(
            40,
            y,
            f"{task.title} | {task.category} | {task.priority} | {task.due_date} | {'Completed' if task.completed else 'Pending'}"
        )

        y -= 20

        if y < 50:
            pdf.showPage()
            y = 800

    pdf.save()

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="tasks.pdf",
        mimetype="application/pdf"
    )
@main.route("/export/excel")
@login_required
def export_excel():

    tasks = Task.query.filter_by(user_id=current_user.id).all()

    wb = Workbook()

    ws = wb.active

    ws.title = "Tasks"

    ws.append([
        "Title",
        "Category",
        "Priority",
        "Due Date",
        "Status"
    ])

    for task in tasks:

        ws.append([
            task.title,
            task.category,
            task.priority,
            str(task.due_date),
            "Completed" if task.completed else "Pending"
        ])

    output = io.BytesIO()

    wb.save(output)

    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name="tasks.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )