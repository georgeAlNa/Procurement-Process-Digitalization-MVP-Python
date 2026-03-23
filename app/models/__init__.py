"""
Models package.

Importing all models here ensures SQLAlchemy's metadata
is populated when db.create_all() or Flask-Migrate is invoked.
"""

from app.models.product import Product
from app.models.raw_material import RawMaterial
from app.models.bom import BOM
from app.models.vendor import Vendor
from app.models.purchase_request import PurchaseRequest, PRStatus
from app.models.rfq import RFQ, RFQStatus

__all__ = [
    "Product",
    "RawMaterial",
    "BOM",
    "Vendor",
    "PurchaseRequest",
    "PRStatus",
    "RFQ",
    "RFQStatus",
]
