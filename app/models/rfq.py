"""
RFQ (Request for Quotation) model.

Generated from an Approved Purchase Request and sent to a
single vendor. One PR can have multiple RFQs (one per vendor),
following the factory's practice of collecting 3 quotes.

Status lifecycle:
    SENT → RECEIVED → CLOSED
"""

from __future__ import annotations
from datetime import datetime
from enum import Enum
from app.extensions import db


class RFQStatus(str, Enum):
    """Allowed statuses for an RFQ."""

    SENT = "Sent"
    RECEIVED = "Received"
    CLOSED = "Closed"


class RFQ(db.Model):
    """A Request for Quotation sent to a single vendor."""

    __tablename__ = "rfqs"

    id: int = db.Column(db.Integer, primary_key=True)

    # ── Document Identity ─────────────────────────────────────────────────
    rfq_number: str = db.Column(db.String(30), unique=True, nullable=False)

    # ── Foreign Keys ──────────────────────────────────────────────────────
    pr_id: int = db.Column(
        db.Integer, db.ForeignKey("purchase_requests.id"), nullable=False
    )
    vendor_id: int = db.Column(
        db.Integer, db.ForeignKey("vendors.id"), nullable=False
    )

    # ── Dates ─────────────────────────────────────────────────────────────
    quotation_due_date: datetime = db.Column(db.Date, nullable=False)

    # ── Workflow ──────────────────────────────────────────────────────────
    status: str = db.Column(
        db.String(20), nullable=False, default=RFQStatus.SENT.value
    )
    notes: str = db.Column(db.Text, nullable=True)

    # ── Timestamps ────────────────────────────────────────────────────────
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Relationships ──────────────────────────────────────────────────────
    purchase_request = db.relationship("PurchaseRequest", back_populates="rfqs")
    vendor = db.relationship("Vendor", back_populates="rfqs")

    @property
    def status_badge_class(self) -> str:
        """Returns Bootstrap badge CSS class based on current status."""
        mapping = {
            RFQStatus.SENT.value: "primary",
            RFQStatus.RECEIVED.value: "info",
            RFQStatus.CLOSED.value: "secondary",
        }
        return mapping.get(self.status, "secondary")

    def __repr__(self) -> str:
        return f"<RFQ {self.rfq_number} for PR:{self.pr_id} [{self.status}]>"
