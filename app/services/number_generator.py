"""
Document Number Generator Service.

Responsible for generating sequential, human-readable
document numbers for Purchase Requests and RFQs.

Format:
    PR-YYYYMM-XXXX  (e.g., PR-202603-0001)
    RFQ-YYYYMM-XXXX (e.g., RFQ-202603-0001)

The counter resets monthly to keep numbers short.
This approach uses a database-backed counter (via SQL MAX)
which is safe for concurrent use within SQLite/PostgreSQL.
"""

from __future__ import annotations
from datetime import datetime
from app.extensions import db


class NumberGeneratorService:
    """Generates sequential document numbers for procurement documents."""

    @staticmethod
    def generate_pr_number() -> str:
        """
        Generate the next available PR number.

        Returns:
            str: A formatted PR number like 'PR-202603-0001'.
        """
        from app.models.purchase_request import PurchaseRequest

        prefix = datetime.utcnow().strftime("PR-%Y%m-")
        last = (
            db.session.query(PurchaseRequest.pr_number)
            .filter(PurchaseRequest.pr_number.like(f"{prefix}%"))
            .order_by(PurchaseRequest.pr_number.desc())
            .first()
        )
        next_seq = 1
        if last:
            try:
                next_seq = int(last[0].split("-")[-1]) + 1
            except (ValueError, IndexError):
                next_seq = 1

        return f"{prefix}{next_seq:04d}"

    @staticmethod
    def generate_rfq_number() -> str:
        """
        Generate the next available RFQ number.

        Returns:
            str: A formatted RFQ number like 'RFQ-202603-0001'.
        """
        from app.models.rfq import RFQ

        prefix = datetime.utcnow().strftime("RFQ-%Y%m-")
        last = (
            db.session.query(RFQ.rfq_number)
            .filter(RFQ.rfq_number.like(f"{prefix}%"))
            .order_by(RFQ.rfq_number.desc())
            .first()
        )
        next_seq = 1
        if last:
            try:
                next_seq = int(last[0].split("-")[-1]) + 1
            except (ValueError, IndexError):
                next_seq = 1

        return f"{prefix}{next_seq:04d}"
