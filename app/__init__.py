from flask import Flask
from .config import DevelopmentConfig
from .extensions import db, jwt, migrate, limiter
from . import models
from .routes import auth_bp
from .tasks import task_bp

from flasgger import Swagger

def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(auth_bp)
    app.register_blueprint(task_bp)
    limiter.init_app(app)

    swagger_config = {
            "headers": [],
            "specs": [
                {
                    "endpoint": "apispec",
                    "route": "/apispec.json",
                    "rule_filter": lambda rule: True,
                    "model_filter": lambda tag: True,
                }
            ],
            "static_url_path": "/flasgger_static",
            "swagger_ui": True,
            "specs_route": "/apidocs/",
        }

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Task Manager API",
            "version": "1.0.0",
        },
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Enter your JWT token in the format: Bearer <token>",
            }
        },
    }
    Swagger(app=app, config=swagger_config, template=swagger_template)
    return app