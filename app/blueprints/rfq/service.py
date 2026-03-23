"""
RFQ Service.

Contains all business logic related to Requests for Quotation.
Key rule enforced here: an RFQ can only be generated from
an APPROVED Purchase Request.
"""

from __future__ import annotations
from typing import Optional

from app.extensions import db
from app.models.rfq import RFQ, RFQStatus
from app.models.purchase_request import PurchaseRequest, PRStatus
from app.services.number_generator import NumberGeneratorService


class RFQService:
    """Business logic layer for RFQ operations."""

    @staticmethod
    def create(
        pr_id: int,
        vendor_id: int,
        quotation_due_date,
        notes: Optional[str] = None,
    ) -> RFQ:
        """
        Create and persist a new RFQ from an Approved PR.

        Args:
            pr_id: FK to the source Purchase Request (must be APPROVED).
            vendor_id: FK to the target vendor.
            quotation_due_date: Deadline for the vendor to submit quotes.
            notes: Optional vendor instructions or context.

        Returns:
            RFQ: The newly created RFQ instance.

        Raises:
            ValueError: If the PR does not exist or is not APPROVED.
        """
        pr = db.session.get(PurchaseRequest, pr_id)
        if not pr:
            raise ValueError(f"Purchase Request with ID {pr_id} not found.")

        if pr.status != PRStatus.APPROVED.value:
            raise ValueError(
                f"RFQ cannot be created. PR {pr.pr_number} is currently "
                f"'{pr.status}'. Only APPROVED requests can generate an RFQ."
            )

        rfq_number = NumberGeneratorService.generate_rfq_number()

        rfq = RFQ(
            rfq_number=rfq_number,
            pr_id=pr_id,
            vendor_id=vendor_id,
            quotation_due_date=quotation_due_date,
            notes=notes,
            status=RFQStatus.SENT.value,
        )
        db.session.add(rfq)
        db.session.commit()
        return rfq

    @staticmethod
    def get_all() -> list[RFQ]:
        """Retrieve all RFQs, newest first."""
        return RFQ.query.order_by(RFQ.created_at.desc()).all()

    @staticmethod
    def get_by_id(rfq_id: int) -> Optional[RFQ]:
        """Retrieve a single RFQ by primary key."""
        return db.session.get(RFQ, rfq_id)

    @staticmethod
    def get_by_pr(pr_id: int) -> list[RFQ]:
        """Retrieve all RFQs linked to a specific PR."""
        return RFQ.query.filter_by(pr_id=pr_id).order_by(RFQ.created_at.desc()).all()
