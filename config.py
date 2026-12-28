import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base config"""
    JWT_SECRET = os.getenv("JWT_SECRET")
    JWT_LIFETIME_MINUTES = 15

class DevelopmentConfig(Config):
    """Dev config"""
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///food_assistance.db")

class TestingConfig(Config):
    """Test config"""
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

class ProductionConfig(Config):
    """Prod config"""
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
