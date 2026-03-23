"""RFQ Blueprint."""

from flask import Blueprint

rfq_bp = Blueprint("rfq", __name__, url_prefix="/rfqs")

from app.blueprints.rfq import routes  # noqa: E402, F401
