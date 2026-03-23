"""
PurchaseRequest (PR) model.

The central document in the procurement workflow.
A PR is created by the planning team and must be approved
before an RFQ can be generated.

Status lifecycle:
    DRAFT → APPROVED → (RFQ generated)
    DRAFT → REJECTED
"""

from __future__ import annotations
from datetime import datetime
from enum import Enum
from app.extensions import db


class PRStatus(str, Enum):
    """Allowed statuses for a Purchase Request."""

    DRAFT = "Draft"
    APPROVED = "Approved"
    REJECTED = "Rejected"


class PurchaseRequest(db.Model):
    """A formal request to procure a raw material."""

    __tablename__ = "purchase_requests"

    id: int = db.Column(db.Integer, primary_key=True)

    # ── Document Identity ─────────────────────────────────────────────────
    pr_number: str = db.Column(db.String(30), unique=True, nullable=False)

    # ── Material Details ──────────────────────────────────────────────────
    product_id: int = db.Column(
        db.Integer, db.ForeignKey("products.id"), nullable=False
    )
    material_id: int = db.Column(
        db.Integer, db.ForeignKey("raw_materials.id"), nullable=False
    )
    quantity: float = db.Column(db.Float, nullable=False)
    unit_of_measure: str = db.Column(db.String(30), nullable=False)

    # ── Dates & People ────────────────────────────────────────────────────
    requested_date: datetime = db.Column(db.Date, nullable=False)
    requester_name: str = db.Column(db.String(200), nullable=False)
    notes: str = db.Column(db.Text, nullable=True)

    # ── Workflow ──────────────────────────────────────────────────────────
    status: str = db.Column(
        db.String(20), nullable=False, default=PRStatus.DRAFT.value
    )
    approved_by: str = db.Column(db.String(200), nullable=True)
    approved_at: datetime = db.Column(db.DateTime, nullable=True)
    rejection_reason: str = db.Column(db.Text, nullable=True)

    # ── Timestamps ────────────────────────────────────────────────────────
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at: datetime = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # ── Relationships ──────────────────────────────────────────────────────
    product = db.relationship("Product", back_populates="purchase_requests")
    raw_material = db.relationship("RawMaterial", back_populates="purchase_requests")
    rfqs = db.relationship(
        "RFQ", back_populates="purchase_request", cascade="all, delete-orphan"
    )

    # ── Computed Properties ───────────────────────────────────────────────
    @property
    def is_approved(self) -> bool:
        """Returns True if this PR has been approved."""
        return self.status == PRStatus.APPROVED.value

    @property
    def can_generate_rfq(self) -> bool:
        """Returns True only if an RFQ can be generated from this PR."""
        return self.is_approved

    @property
    def status_badge_class(self) -> str:
        """Returns Bootstrap badge CSS class based on current status."""
        mapping = {
            PRStatus.DRAFT.value: "secondary",
            PRStatus.APPROVED.value: "success",
            PRStatus.REJECTED.value: "danger",
        }
        return mapping.get(self.status, "secondary")

    def __repr__(self) -> str:
        return f"<PurchaseRequest {self.pr_number} [{self.status}]>"
