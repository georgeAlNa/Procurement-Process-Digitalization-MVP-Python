"""
Vendor model.

Represents a supplier/vendor from whom raw materials
are sourced. One vendor can be associated with many RFQs.
"""

from __future__ import annotations
from datetime import datetime
from app.extensions import db


class Vendor(db.Model):
    """A vendor/supplier that the factory procures materials from."""

    __tablename__ = "vendors"

    id: int = db.Column(db.Integer, primary_key=True)
    name: str = db.Column(db.String(200), nullable=False)
    contact_name: str = db.Column(db.String(200), nullable=True)
    email: str = db.Column(db.String(200), nullable=True)
    phone: str = db.Column(db.String(50), nullable=True)
    country: str = db.Column(db.String(100), nullable=True)
    address: str = db.Column(db.Text, nullable=True)
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Relationships ──────────────────────────────────────────────────────
    rfqs = db.relationship("RFQ", back_populates="vendor")

    def __repr__(self) -> str:
        return f"<Vendor {self.name}>"
