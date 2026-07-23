from datetime import date
from app import app
from extensions import db
from models import User, Task
from email_utils import send_due_reminder

with app.app_context():

    tasks = Task.query.filter_by(completed=False).all()

    for task in tasks:
        if task.due_date == date.today():
            user = User.query.get(task.user_id)
            send_due_reminder(user, task)

print("Reminders sent.")