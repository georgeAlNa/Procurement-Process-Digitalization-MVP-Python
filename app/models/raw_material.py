"""
RawMaterial model.

Represents a purchasable raw material used in the
Bill of Materials (BOM) for one or more products.
"""

from __future__ import annotations
from datetime import datetime
from app.extensions import db


class RawMaterial(db.Model):
    """A raw material that can be procured from vendors."""

    __tablename__ = "raw_materials"

    id: int = db.Column(db.Integer, primary_key=True)
    code: str = db.Column(db.String(50), unique=True, nullable=False)
    name: str = db.Column(db.String(200), nullable=False)
    unit_of_measure: str = db.Column(db.String(30), nullable=False)  # KG, TON, PCS…
    description: str = db.Column(db.Text, nullable=True)
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Relationships ──────────────────────────────────────────────────────
    bom_entries = db.relationship(
        "BOM", back_populates="raw_material", cascade="all, delete-orphan"
    )
    purchase_requests = db.relationship(
        "PurchaseRequest", back_populates="raw_material"
    )

    def __repr__(self) -> str:
        return f"<RawMaterial {self.code}: {self.name}>"
