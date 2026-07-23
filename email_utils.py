from flask_mail import Message
from extensions import mail

def send_due_reminder(user, task):
    msg = Message(
        subject="Task Reminder",
        sender="noreply@todoapp.com",
        recipients=[user.email]
    )

    msg.body = f"""
Hello {user.name},

This is a reminder that your task is due today.

Task: {task.title}
Category: {task.category}
Priority: {task.priority}

Please complete it on time.

Regards,
Todo App
"""

    mail.send(msg)