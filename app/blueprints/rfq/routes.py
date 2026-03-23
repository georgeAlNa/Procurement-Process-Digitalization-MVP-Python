"""
RFQ Blueprint Routes.

Handles RFQ creation and PDF download.
The most critical route is /download/<rfq_id> which streams
the ReportLab-generated PDF directly to the browser.
"""

from __future__ import annotations
from flask import (
    render_template,
    redirect,
    url_for,
    flash,
    request,
    Response,
    make_response,
)

from app.blueprints.rfq import rfq_bp
from app.blueprints.rfq.forms import RFQForm
from app.blueprints.rfq.service import RFQService
from app.blueprints.purchase_requests.service import PurchaseRequestService
from app.models.vendor import Vendor
from app.services.pdf_service import PDFService


@rfq_bp.route("/", methods=["GET"])
def list_rfqs():
    """Display all RFQs."""
    rfqs = RFQService.get_all()
    return render_template(
        "rfq/list.html",
        rfqs=rfqs,
        title="Requests for Quotation",
    )


@rfq_bp.route("/create", methods=["GET", "POST"])
def create_rfq():
    """
    Create a new RFQ.

    Requires a valid, APPROVED pr_id as a query parameter.
    After successful creation, immediately redirects to the
    RFQ detail page which offers a PDF download button.
    """
    pr_id = request.args.get("pr_id", type=int)
    if not pr_id:
        flash("No Purchase Request specified. Please start from a PR.", "danger")
        return redirect(url_for("purchase_requests.list_prs"))

    pr = PurchaseRequestService.get_by_id(pr_id)
    if not pr:
        flash("Purchase Request not found.", "danger")
        return redirect(url_for("purchase_requests.list_prs"))

    if not pr.can_generate_rfq:
        flash(
            f"PR <strong>{pr.pr_number}</strong> must be <strong>Approved</strong> "
            f"before an RFQ can be generated. Current status: {pr.status}.",
            "warning",
        )
        return redirect(url_for("purchase_requests.detail_pr", pr_id=pr_id))

    form = RFQForm()
    form.vendor_id.choices = [
        (v.id, f"{v.name} ({v.country or 'N/A'})")
        for v in Vendor.query.order_by(Vendor.name).all()
    ]

    if form.validate_on_submit():
        try:
            rfq = RFQService.create(
                pr_id=pr_id,
                vendor_id=form.vendor_id.data,
                quotation_due_date=form.quotation_due_date.data,
                notes=form.notes.data,
            )
            flash(
                f"RFQ <strong>{rfq.rfq_number}</strong> created. "
                f"Download your PDF below.",
                "success",
            )
            return redirect(url_for("rfq.detail_rfq", rfq_id=rfq.id))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template(
        "rfq/create.html",
        form=form,
        pr=pr,
        title=f"New RFQ for {pr.pr_number}",
    )


@rfq_bp.route("/<int:rfq_id>", methods=["GET"])
def detail_rfq(rfq_id: int):
    """Display RFQ detail with PDF download button."""
    rfq = RFQService.get_by_id(rfq_id)
    if not rfq:
        flash("RFQ not found.", "danger")
        return redirect(url_for("rfq.list_rfqs"))

    return render_template(
        "rfq/detail.html",
        rfq=rfq,
        title=f"RFQ – {rfq.rfq_number}",
    )


@rfq_bp.route("/<int:rfq_id>/download-pdf", methods=["GET"])
def download_pdf(rfq_id: int):
    """
    Generate and stream the RFQ PDF to the browser.

    The PDF is generated in-memory by PDFService and returned
    as an attachment so the browser triggers a file download.
    """
    rfq = RFQService.get_by_id(rfq_id)
    if not rfq:
        flash("RFQ not found.", "danger")
        return redirect(url_for("rfq.list_rfqs"))

    try:
        pdf_bytes = PDFService.generate_rfq_pdf(rfq)
    except Exception as exc:
        flash(f"PDF generation failed: {exc}", "danger")
        return redirect(url_for("rfq.detail_rfq", rfq_id=rfq_id))

    response: Response = make_response(pdf_bytes)
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = (
        f'attachment; filename="{rfq.rfq_number}.pdf"'
    )
    return response
