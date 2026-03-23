"""
Purchase Request Blueprint Routes.

All routes delegate business logic to PurchaseRequestService.
Routes are responsible only for HTTP concerns: request parsing,
response rendering, and flash messages.
"""

from __future__ import annotations
from flask import render_template, redirect, url_for, flash, request

from app.blueprints.purchase_requests import pr_bp
from app.blueprints.purchase_requests.forms import (
    PurchaseRequestForm,
    ApprovalForm,
    RejectionForm,
)
from app.blueprints.purchase_requests.service import PurchaseRequestService
from app.models.product import Product
from app.models.raw_material import RawMaterial
from app.models.purchase_request import PRStatus


@pr_bp.route("/", methods=["GET"])
def list_prs():
    """Display all Purchase Requests with optional status filter."""
    status_filter = request.args.get("status", "")
    prs = PurchaseRequestService.get_all(
        status_filter=status_filter if status_filter else None
    )
    statuses = [s.value for s in PRStatus]
    return render_template(
        "purchase_requests/list.html",
        prs=prs,
        statuses=statuses,
        current_status=status_filter,
        title="Purchase Requests",
    )


@pr_bp.route("/create", methods=["GET", "POST"])
def create_pr():
    """Handle Purchase Request creation."""
    form = PurchaseRequestForm()

    # Populate dynamic select choices from DB
    form.product_id.choices = [
        (p.id, f"{p.code} – {p.name}") for p in Product.query.order_by(Product.name).all()
    ]
    form.material_id.choices = [
        (m.id, f"{m.code} – {m.name}")
        for m in RawMaterial.query.order_by(RawMaterial.name).all()
    ]

    if form.validate_on_submit():
        try:
            pr = PurchaseRequestService.create(
                product_id=form.product_id.data,
                material_id=form.material_id.data,
                quantity=form.quantity.data,
                unit_of_measure=form.unit_of_measure.data,
                requested_date=form.requested_date.data,
                requester_name=form.requester_name.data,
                notes=form.notes.data,
            )
            flash(
                f"Purchase Request <strong>{pr.pr_number}</strong> created successfully.",
                "success",
            )
            return redirect(url_for("purchase_requests.detail_pr", pr_id=pr.id))
        except Exception as exc:
            flash(f"Error creating PR: {exc}", "danger")

    return render_template(
        "purchase_requests/create.html",
        form=form,
        title="New Purchase Request",
    )


@pr_bp.route("/<int:pr_id>", methods=["GET"])
def detail_pr(pr_id: int):
    """Display a single Purchase Request with approval/rejection forms."""
    pr = PurchaseRequestService.get_by_id(pr_id)
    if not pr:
        flash("Purchase Request not found.", "danger")
        return redirect(url_for("purchase_requests.list_prs"))

    approval_form = ApprovalForm(prefix="approve")
    rejection_form = RejectionForm(prefix="reject")

    return render_template(
        "purchase_requests/detail.html",
        pr=pr,
        approval_form=approval_form,
        rejection_form=rejection_form,
        title=f"PR – {pr.pr_number}",
    )


@pr_bp.route("/<int:pr_id>/approve", methods=["POST"])
def approve_pr(pr_id: int):
    """Handle PR approval action."""
    form = ApprovalForm(prefix="approve")
    if form.validate_on_submit():
        try:
            pr = PurchaseRequestService.approve(
                pr_id=pr_id, approved_by=form.approved_by.data
            )
            flash(
                f"PR <strong>{pr.pr_number}</strong> approved by {pr.approved_by}.",
                "success",
            )
        except ValueError as exc:
            flash(str(exc), "danger")
    else:
        flash("Validation error. Please enter the approver's name.", "danger")

    return redirect(url_for("purchase_requests.detail_pr", pr_id=pr_id))


@pr_bp.route("/<int:pr_id>/reject", methods=["POST"])
def reject_pr(pr_id: int):
    """Handle PR rejection action."""
    form = RejectionForm(prefix="reject")
    if form.validate_on_submit():
        try:
            pr = PurchaseRequestService.reject(
                pr_id=pr_id, rejection_reason=form.rejection_reason.data
            )
            flash(f"PR <strong>{pr.pr_number}</strong> has been rejected.", "warning")
        except ValueError as exc:
            flash(str(exc), "danger")
    else:
        flash("Validation error. Please provide a rejection reason.", "danger")

    return redirect(url_for("purchase_requests.detail_pr", pr_id=pr_id))
