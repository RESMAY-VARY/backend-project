from config import DevelopmentConfig, TestingConfig, ProductionConfig
from flask import Flask
from .extensions import db, migrate
from .routes import main_bp

def create_app(config_name):
    # create
    app = Flask(__name__)

    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }

    # configure
    app.config.from_object(config_map[config_name])

    # connect the tools
    db.init_app(app)
    migrate.init_app(app, db)

    # register blueprints
    app.register_blueprint(main_bp)

    # return
    return app
