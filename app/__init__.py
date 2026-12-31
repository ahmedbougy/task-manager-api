from flask import Flask
from .config import DevelopmentConfig
from .extensions import db, jwt, migrate, limiter
from . import models
from .routes import auth_bp
from .tasks import task_bp

def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(auth_bp)
    app.register_blueprint(task_bp)
    limiter.init_app(app)
    return app