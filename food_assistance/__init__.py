from config import DevelopmentConfig, TestingConfig, ProductionConfig
from flask import Flask
from .extensions import db, migrate
from .routes import main_bp


def create_app(config_name):
    app = Flask(__name__)

    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }
    app.config.from_object(config_map[config_name])

    if len(app.config.get("JWT_SECRET") or "") < 32:
        raise RuntimeError("JWT_SECRET must be at least 32 characters")

    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(main_bp)
    return app
