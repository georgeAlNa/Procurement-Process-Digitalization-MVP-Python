"""
BOM (Bill of Materials) model.

Association table between Product and RawMaterial.
Each row defines how much of a raw material is required
per unit of a specific product.
"""

from __future__ import annotations
from datetime import datetime
from app.extensions import db


class BOM(db.Model):
    """A single line in a product's Bill of Materials."""

    __tablename__ = "bom"

    id: int = db.Column(db.Integer, primary_key=True)
    product_id: int = db.Column(
        db.Integer, db.ForeignKey("products.id"), nullable=False
    )
    material_id: int = db.Column(
        db.Integer, db.ForeignKey("raw_materials.id"), nullable=False
    )
    quantity_per_unit: float = db.Column(db.Float, nullable=False, default=1.0)
    unit_of_measure: str = db.Column(db.String(30), nullable=False)
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Relationships ──────────────────────────────────────────────────────
    product = db.relationship("Product", back_populates="bom_entries")
    raw_material = db.relationship("RawMaterial", back_populates="bom_entries")

    # ── Constraints ───────────────────────────────────────────────────────
    __table_args__ = (
        db.UniqueConstraint("product_id", "material_id", name="uq_bom_product_material"),
    )

    def __repr__(self) -> str:
        return f"<BOM Product:{self.product_id} → Material:{self.material_id}>"
