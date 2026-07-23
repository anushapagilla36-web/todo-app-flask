from flask_login import UserMixin
from extensions import db, login_manager
from datetime import datetime

# -----------------------------
# User Loader
# -----------------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# -----------------------------
# User Model
# -----------------------------
class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    profile_pic = db.Column(
        db.String(200),
        default="default.png"
    )

    tasks = db.relationship(
        "Task",
        backref="owner",
        lazy=True,
        cascade="all, delete"
    )
    profile_pic = db.Column(db.String(255), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    bio = db.Column(db.String(300), nullable=True)

# -----------------------------
# Task Model
# -----------------------------
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    category = db.Column(db.String(50))
    priority = db.Column(db.String(20))
    due_date = db.Column(db.Date)
    completed = db.Column(db.Boolean, default=False)
    pinned = db.Column(db.Boolean, default=False)
    
    attachment = db.Column(db.String(255), nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))