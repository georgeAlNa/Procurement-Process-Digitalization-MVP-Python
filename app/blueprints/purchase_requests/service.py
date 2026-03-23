"""
Purchase Request Service.

Contains all business logic related to Purchase Requests.
Routes delegate to this service; models remain dumb data containers.

Responsibilities:
    - Create a new PR with auto-generated PR number.
    - Approve a PR (with manager name).
    - Reject a PR (with reason).
    - Retrieve PRs with optional filters.
"""

from __future__ import annotations
from datetime import datetime
from typing import Optional

from app.extensions import db
from app.models.purchase_request import PurchaseRequest, PRStatus
from app.services.number_generator import NumberGeneratorService


class PurchaseRequestService:
    """Business logic layer for Purchase Request operations."""

    @staticmethod
    def create(
        product_id: int,
        material_id: int,
        quantity: float,
        unit_of_measure: str,
        requested_date,
        requester_name: str,
        notes: Optional[str] = None,
    ) -> PurchaseRequest:
        """
        Create and persist a new Purchase Request in DRAFT status.

        Args:
            product_id: FK to the related product.
            material_id: FK to the raw material being requested.
            quantity: Amount of material requested.
            unit_of_measure: Unit string (KG, TON, PCS, etc.).
            requested_date: Date the material is needed by.
            requester_name: Name of the person creating the PR.
            notes: Optional additional context.

        Returns:
            PurchaseRequest: The newly created PR instance.
        """
        pr_number = NumberGeneratorService.generate_pr_number()

        pr = PurchaseRequest(
            pr_number=pr_number,
            product_id=product_id,
            material_id=material_id,
            quantity=quantity,
            unit_of_measure=unit_of_measure,
            requested_date=requested_date,
            requester_name=requester_name,
            notes=notes,
            status=PRStatus.DRAFT.value,
        )
        db.session.add(pr)
        db.session.commit()
        return pr

    @staticmethod
    def approve(pr_id: int, approved_by: str) -> PurchaseRequest:
        """
        Approve a Purchase Request.

        Args:
            pr_id: ID of the PR to approve.
            approved_by: Name of the approving manager.

        Returns:
            PurchaseRequest: The updated PR.

        Raises:
            ValueError: If the PR is not in DRAFT status.
        """
        pr = PurchaseRequestService._get_or_404(pr_id)

        if pr.status != PRStatus.DRAFT.value:
            raise ValueError(
                f"PR {pr.pr_number} cannot be approved. Current status: {pr.status}"
            )

        pr.status = PRStatus.APPROVED.value
        pr.approved_by = approved_by
        pr.approved_at = datetime.utcnow()
        db.session.commit()
        return pr

    @staticmethod
    def reject(pr_id: int, rejection_reason: str) -> PurchaseRequest:
        """
        Reject a Purchase Request.

        Args:
            pr_id: ID of the PR to reject.
            rejection_reason: Explanation for rejection.

        Returns:
            PurchaseRequest: The updated PR.

        Raises:
            ValueError: If the PR is not in DRAFT status.
        """
        pr = PurchaseRequestService._get_or_404(pr_id)

        if pr.status != PRStatus.DRAFT.value:
            raise ValueError(
                f"PR {pr.pr_number} cannot be rejected. Current status: {pr.status}"
            )

        pr.status = PRStatus.REJECTED.value
        pr.rejection_reason = rejection_reason
        db.session.commit()
        return pr

    @staticmethod
    def get_all(status_filter: Optional[str] = None) -> list[PurchaseRequest]:
        """
        Retrieve all PRs, optionally filtered by status.

        Args:
            status_filter: Optional status string to filter by.

        Returns:
            list[PurchaseRequest]: List of matching PRs, newest first.
        """
        query = PurchaseRequest.query.order_by(PurchaseRequest.created_at.desc())
        if status_filter:
            query = query.filter_by(status=status_filter)
        return query.all()

    @staticmethod
    def get_by_id(pr_id: int) -> Optional[PurchaseRequest]:
        """Retrieve a single PR by its primary key."""
        return db.session.get(PurchaseRequest, pr_id)

    @staticmethod
    def _get_or_404(pr_id: int) -> PurchaseRequest:
        """Retrieve a PR or raise a 404-style ValueError."""
        pr = db.session.get(PurchaseRequest, pr_id)
        if not pr:
            raise ValueError(f"Purchase Request with ID {pr_id} not found.")
        return pr
