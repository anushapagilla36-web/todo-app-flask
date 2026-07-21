from flask import Flask

from config import Config
from extensions import db, mail, login_manager

app = Flask(__name__)
app.config.from_object(Config)

# Initialize Extensions
db.init_app(app)
mail.init_app(app)
login_manager.init_app(app)

login_manager.login_view = "main.login"
login_manager.login_message_category = "info"

# Import models and routes AFTER app creation
import models
from routes import main

app.register_blueprint(main)

# Create database
with app.app_context():
    db.create_all()
print(app.url_map)
if __name__ == "__main__":
    app.run(debug=True)