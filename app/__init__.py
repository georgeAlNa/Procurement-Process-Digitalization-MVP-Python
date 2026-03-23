"""
Application Factory.

Uses the factory pattern to allow multiple instances of the app
(e.g., for testing) and to avoid circular imports by deferring
extension initialization.
"""

from __future__ import annotations
import os
from flask import Flask

from app.config import config_by_name
from app.extensions import db, migrate, csrf


def create_app(config_name: str | None = None) -> Flask:
    """
    Flask application factory.

    Args:
        config_name: One of 'development', 'production', 'testing'.
                     Defaults to FLASK_ENV env var or 'development'.

    Returns:
        Flask: The fully configured application instance.
    """
    app = Flask(__name__, instance_relative_config=False)

    # ── Load Configuration ────────────────────────────────────────────────
    env = config_name or os.environ.get("FLASK_ENV", "development")
    app.config.from_object(config_by_name.get(env, config_by_name["default"]))

    # ── Initialize Extensions ─────────────────────────────────────────────
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # ── Register Blueprints ───────────────────────────────────────────────
    from app.blueprints.main import main_bp
    from app.blueprints.purchase_requests import pr_bp
    from app.blueprints.rfq import rfq_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(pr_bp)
    app.register_blueprint(rfq_bp)

    # ── Import models so Flask-Migrate detects them ───────────────────────
    with app.app_context():
        from app.models import (  # noqa: F401
            Product, RawMaterial, BOM, Vendor, PurchaseRequest, RFQ
        )

    # ── Register Template Filters ─────────────────────────────────────────
    @app.template_filter("datetime_fmt")
    def datetime_fmt(value, fmt: str = "%d %b %Y"):
        """Format a date/datetime object for display in templates."""
        if value is None:
            return "—"
        return value.strftime(fmt)

    # ── Shell Context ─────────────────────────────────────────────────────
    @app.shell_context_processor
    def make_shell_context():
        from app.models import Product, RawMaterial, BOM, Vendor, PurchaseRequest, RFQ
        return {
            "db": db,
            "Product": Product,
            "RawMaterial": RawMaterial,
            "BOM": BOM,
            "Vendor": Vendor,
            "PurchaseRequest": PurchaseRequest,
            "RFQ": RFQ,
        }

    return app
