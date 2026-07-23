from flask import send_file
from reportlab.pdfgen import canvas
from openpyxl import Workbook
import io
from sqlalchemy import func
from werkzeug.utils import secure_filename
from flask import current_app
import os
from datetime import datetime, date
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
    abort,
    send_from_directory
)
from flask import send_from_directory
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
from flask_login import current_user

@main.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for("main.dashboard"))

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

    if sort == "newest":
        query = query.order_by(Task.id.desc())

    elif sort == "oldest":
        query = query.order_by(Task.id.asc())

    elif sort == "due":
        query = query.order_by(Task.due_date.asc())

    elif sort == "high":
        query = query.order_by(Task.priority.desc())

    tasks = query.order_by(Task.pinned.desc(), Task.id.desc()).all()

    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.completed])
    pending_tasks = total_tasks - completed_tasks

    progress = 0
    if total_tasks > 0:
        progress = int((completed_tasks / total_tasks) * 100)

    # Category statistics
    category_data = (
        db.session.query(Task.category, func.count(Task.id))
        .filter(Task.user_id == current_user.id)
        .group_by(Task.category)
        .all()
    )

    category_labels = [row[0] for row in category_data]
    category_counts = [row[1] for row in category_data]
    category_data = (
    db.session.query(Task.category, func.count(Task.id))
    .filter(Task.user_id == current_user.id)
    .group_by(Task.category)
    .all()
    )

    category_labels = [item[0] for item in category_data]
    category_counts = [item[1] for item in category_data]
    from datetime import date

    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.completed])
    pending_tasks = len([t for t in tasks if not t.completed])

    overdue_tasks = len([
    t for t in tasks
    if t.due_date and t.due_date < date.today() and not t.completed
   ])
    notification_count = overdue_tasks + len([
    t for t in tasks
    if t.due_date == date.today() and not t.completed
])
    total_tasks = Task.query.filter_by(user_id=current_user.id).count()

    completed_tasks = Task.query.filter_by(
    user_id=current_user.id,
    completed=True
    ).count()

    pending_tasks = Task.query.filter_by(
    user_id=current_user.id,
    completed=False
    ).count()

    overdue_tasks = Task.query.filter(
        Task.user_id == current_user.id,
        Task.completed == False,
        Task.due_date < date.today()
    ).count()

    progress = 0
    if total_tasks:
       progress = int((completed_tasks / total_tasks) * 100)
       from datetime import date

       today = date.today()

       total_tasks = len(tasks)

       completed_tasks = sum(task.completed for task in tasks)

       pending_tasks = total_tasks - completed_tasks

       overdue_tasks = sum(
       1
    for task in tasks
    if task.due_date and task.due_date < today and not task.completed
)
    return render_template(
        "dashboard.html",
        tasks=tasks,
        today=date.today(),
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        overdue_tasks=overdue_tasks,
        notification_count=notification_count,
        search=search,
        progress=progress
)
    
# -----------------------------
# Add Task
# -----------------------------
from werkzeug.utils import secure_filename
import os

@main.route("/add_task", methods=["POST"])
@login_required
def add_task():

    title = request.form["title"]
    description = request.form.get("description")
    category = request.form["category"]
    priority = request.form["priority"]

    due_date = request.form.get("due_date")

    if due_date:
        due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
    else:
        due_date = None

    # Handle file upload
    file = request.files.get("attachment")
    filename = None

    if file and file.filename:
        filename = secure_filename(file.filename)
        file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
    task = Task(
    title=title,
    description=description,
    category=category,
    priority=priority,
    due_date=due_date,
    attachment=filename,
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

    flash("Task deleted!", "danger")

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
        task.title = request.form["title"]
        task.description = request.form["description"]
        task.category = request.form["category"]
        task.priority = request.form["priority"]

        due_date = request.form.get("due_date")

        if due_date:
            task.due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        else:
            task.due_date = None

        db.session.commit()

        flash("Task Updated!", "success")

        flash("Task updated!", "info")


        return redirect(url_for("main.dashboard"))

    return render_template("edit_task.html", task=task)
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
@main.route("/pin/<int:id>")
@login_required
def pin_task(id):
    task = Task.query.get_or_404(id)

    if task.user_id != current_user.id:
        abort(403)

    task.pinned = not task.pinned
    db.session.commit()

    return redirect(url_for("main.dashboard"))

@main.route("/download/<filename>")
@login_required
def download_file(filename):

    path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)

    if not os.path.exists(path):
        abort(404)

    image_extensions = (".png", ".jpg", ".jpeg", ".gif", ".webp")

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=not filename.lower().endswith(image_extensions)
    )
@main.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    if request.method == "POST":

        current_user.name = request.form["name"]
        current_user.email = request.form["email"]
        current_user.phone = request.form["phone"]
        current_user.bio = request.form["bio"]

        file = request.files.get("profile_pic")

        if file and file.filename:
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
            current_user.profile_pic = filename

        db.session.commit()

        flash("Profile Updated Successfully!", "success")

        return redirect(url_for("main.profile"))

    return render_template("profile.html")
from werkzeug.security import check_password_hash, generate_password_hash

@main.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():

    if request.method == "POST":

        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if not check_password_hash(current_user.password, current_password):
            flash("Current password is incorrect.", "danger")
            return redirect(url_for("main.change_password"))

        if new_password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("main.change_password"))

        current_user.password = generate_password_hash(new_password)

        db.session.commit()

        flash("Password changed successfully!", "success")

        return redirect(url_for("main.profile"))

    return render_template("change_password.html")
@main.route("/notifications")
@login_required
def notifications():

    today = date.today()

    due_today = Task.query.filter(
        Task.user_id == current_user.id,
        Task.completed == False,
        Task.due_date == today
    ).all()

    overdue = Task.query.filter(
        Task.user_id == current_user.id,
        Task.completed == False,
        Task.due_date < today
    ).all()

    return render_template(
        "notifications.html",
        due_today=due_today,
        overdue=overdue
    )
@main.route("/calendar")
@login_required
def calendar():

    tasks = Task.query.filter_by(user_id=current_user.id).all()

    events.append({
       "title": task.title,
        "start": task.due_date.strftime("%Y-%m-%d"),
         "color":
        "#dc3545" if task.priority == "High"
        else "#ffc107" if task.priority == "Medium"
        else "#198754"
})

    for task in tasks:
        if task.due_date:
            events.append({
                "title": task.title,
                "start": task.due_date.strftime("%Y-%m-%d")
            })

    return render_template(
        "calendar.html",
        events=events
    )