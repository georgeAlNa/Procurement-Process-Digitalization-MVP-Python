"""
Product model.

Represents a finished product manufactured at the factory
(e.g., Product A, Product B). Products have a Bill of Materials
that defines which raw materials are required.
"""

from __future__ import annotations
from datetime import datetime
from app.extensions import db


class Product(db.Model):
    """A finished product produced by the factory."""

    __tablename__ = "products"

    id: int = db.Column(db.Integer, primary_key=True)
    code: str = db.Column(db.String(50), unique=True, nullable=False)
    name: str = db.Column(db.String(200), nullable=False)
    description: str = db.Column(db.Text, nullable=True)
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Relationships ──────────────────────────────────────────────────────
    bom_entries = db.relationship(
        "BOM", back_populates="product", cascade="all, delete-orphan"
    )
    purchase_requests = db.relationship("PurchaseRequest", back_populates="product")

    def __repr__(self) -> str:
        return f"<Product {self.code}: {self.name}>"
