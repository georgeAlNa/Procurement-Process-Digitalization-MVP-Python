"""
Main Blueprint Routes.

Renders the application dashboard with key metrics
summarizing the current state of the procurement pipeline.
"""

from __future__ import annotations
from flask import render_template

from app.blueprints.main import main_bp
from app.models.purchase_request import PurchaseRequest, PRStatus
from app.models.rfq import RFQ
from app.models.vendor import Vendor
from app.models.product import Product


@main_bp.route("/")
def dashboard():
    """Render the main procurement dashboard."""
    # ── KPI Counts ────────────────────────────────────────────────────────
    total_prs = PurchaseRequest.query.count()
    draft_prs = PurchaseRequest.query.filter_by(status=PRStatus.DRAFT.value).count()
    approved_prs = PurchaseRequest.query.filter_by(
        status=PRStatus.APPROVED.value
    ).count()
    rejected_prs = PurchaseRequest.query.filter_by(
        status=PRStatus.REJECTED.value
    ).count()
    total_rfqs = RFQ.query.count()
    total_vendors = Vendor.query.count()
    total_products = Product.query.count()

    # ── Recent Activity ───────────────────────────────────────────────────
    recent_prs = (
        PurchaseRequest.query.order_by(PurchaseRequest.created_at.desc()).limit(5).all()
    )
    recent_rfqs = RFQ.query.order_by(RFQ.created_at.desc()).limit(5).all()

    return render_template(
        "main/dashboard.html",
        title="Dashboard",
        total_prs=total_prs,
        draft_prs=draft_prs,
        approved_prs=approved_prs,
        rejected_prs=rejected_prs,
        total_rfqs=total_rfqs,
        total_vendors=total_vendors,
        total_products=total_products,
        recent_prs=recent_prs,
        recent_rfqs=recent_rfqs,
    )
