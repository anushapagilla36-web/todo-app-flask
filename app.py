from flask import Flask
from datetime import date
from apscheduler.schedulers.background import BackgroundScheduler

from config import Config
from extensions import db, mail, login_manager
from models import Task, User
from email_utils import send_due_reminder
import os

app = Flask(__name__)

app.config.from_object(Config)

UPLOAD_FOLDER = os.path.join("static", "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Extensions
db.init_app(app)
mail.init_app(app)
login_manager.init_app(app)

login_manager.login_view = "main.login"
login_manager.login_message_category = "info"

# Import routes AFTER app creation
from routes import main
app.register_blueprint(main)

# Create database
with app.app_context():
    db.create_all()

print(app.url_map)


# -----------------------------
# Email Reminder Function
# -----------------------------
def send_daily_reminders():
    with app.app_context():
        tasks = Task.query.filter_by(completed=False).all()

        for task in tasks:
            if task.due_date == date.today():
                user = User.query.get(task.user_id)
                send_due_reminder(user, task)

        print("Daily reminders checked.")


# -----------------------------
# APScheduler
# -----------------------------
scheduler = BackgroundScheduler()
scheduler.add_job(send_daily_reminders, "interval", minutes=1)
scheduler.start()


if __name__ == "__main__":
    app.run(debug=True)
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(error):
    return render_template("500.html"), 500  