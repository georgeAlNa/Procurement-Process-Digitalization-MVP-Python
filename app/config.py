"""
Application configuration module.

Follows the 12-factor app pattern: all configuration is loaded
from environment variables, with sane defaults for development.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    """Base configuration shared across all environments."""

    # ── Security ──────────────────────────────────────────────────────────
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "dev-insecure-key-change-in-prod")
    WTF_CSRF_ENABLED: bool = True

    # ── Database ──────────────────────────────────────────────────────────
    SQLALCHEMY_DATABASE_URI: str = os.environ.get(
        "DATABASE_URL", "sqlite:///procurement.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False

    # ── Company Branding (used in PDF generation) ─────────────────────────
    COMPANY_NAME: str = os.environ.get("COMPANY_NAME", "FactoryCo")
    COMPANY_ADDRESS: str = os.environ.get(
        "COMPANY_ADDRESS", "123 Industrial Zone, Damascus, Syria"
    )
    COMPANY_EMAIL: str = os.environ.get("COMPANY_EMAIL", "procurement@factoryco.com")
    COMPANY_PHONE: str = os.environ.get("COMPANY_PHONE", "+963-11-000-0000")


class DevelopmentConfig(BaseConfig):
    """Development-specific configuration."""

    DEBUG: bool = True
    SQLALCHEMY_ECHO: bool = False  # Set True to log SQL queries


class ProductionConfig(BaseConfig):
    """Production-specific configuration."""

    DEBUG: bool = False
    WTF_CSRF_ENABLED: bool = True


class TestingConfig(BaseConfig):
    """Testing-specific configuration."""

    TESTING: bool = True
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///:memory:"
    WTF_CSRF_ENABLED: bool = False


# ── Config registry ────────────────────────────────────────────────────────
config_by_name: dict = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
