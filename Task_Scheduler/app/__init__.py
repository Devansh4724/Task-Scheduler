from flask import Flask
from app.models import db, User, Task
from app.routes.auth import auth_bp
from app.routes.tasks import tasks_bp

def create_app():
    app = Flask(__name__)
    app.secret_key = 'my-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///todo_app.db"
    db.init_app(app)

    with app.app_context():
        db.create_all()

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    return app