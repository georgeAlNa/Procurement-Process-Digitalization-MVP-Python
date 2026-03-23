"""Purchase Requests Blueprint."""

from flask import Blueprint

pr_bp = Blueprint("purchase_requests", __name__, url_prefix="/purchase-requests")

from app.blueprints.purchase_requests import routes  # noqa: E402, F401
