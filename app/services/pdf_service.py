"""
PDF Generation Service.

Responsible for building a professional vendor-ready RFQ PDF
using ReportLab. The PDF is generated entirely in memory
(no temp files) and returned as bytes for streaming to the browser.

Design:
    - PDFService is a stateless class — each call to generate_rfq_pdf
      is self-contained.
    - Company branding (name, address) is injected via Flask's app config.
    - The layout mirrors the standard RFQ template from the project brief.
"""

from __future__ import annotations
from io import BytesIO
from datetime import datetime, date
from typing import TYPE_CHECKING

from flask import current_app
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

if TYPE_CHECKING:
    from app.models.rfq import RFQ


# ── Brand Colors ──────────────────────────────────────────────────────────────
DARK_BLUE = colors.HexColor("#1B3A5C")
GOLD = colors.HexColor("#B8942E")
LIGHT_GRAY = colors.HexColor("#F4F6F8")
MID_GRAY = colors.HexColor("#CCCCCC")
TEXT_DARK = colors.HexColor("#2C2C2C")


class PDFService:
    """Generates procurement PDF documents using ReportLab."""

    @staticmethod
    def generate_rfq_pdf(rfq: "RFQ") -> bytes:
        """
        Generate a professional RFQ PDF document.

        Args:
            rfq: The RFQ model instance (with relationships loaded).

        Returns:
            bytes: The complete PDF file content as bytes.
        """
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=15 * mm,
            bottomMargin=20 * mm,
        )

        styles = getSampleStyleSheet()
        story = PDFService._build_story(rfq, styles)
        doc.build(story, onFirstPage=PDFService._draw_footer)

        buffer.seek(0)
        return buffer.read()

    # ── Private: Story Builder ────────────────────────────────────────────
    @staticmethod
    def _build_story(rfq: "RFQ", styles) -> list:
        """Assembles the full list of Flowable elements for the document."""
        pr = rfq.purchase_request
        vendor = rfq.vendor
        material = pr.raw_material
        product = pr.product

        company_name = current_app.config.get("COMPANY_NAME", "FactoryCo")
        company_address = current_app.config.get("COMPANY_ADDRESS", "")
        company_email = current_app.config.get("COMPANY_EMAIL", "")
        company_phone = current_app.config.get("COMPANY_PHONE", "")

        story = []

        # ── Header: Company + Title ───────────────────────────────────────
        header_data = [
            [
                Paragraph(
                    f"<b><font size='18' color='#{DARK_BLUE.hexval()[2:]}'>"
                    f"{company_name}</font></b><br/>"
                    f"<font size='8' color='#555555'>{company_address}<br/>"
                    f"{company_phone} | {company_email}</font>",
                    styles["Normal"],
                ),
                Paragraph(
                    f"<b><font size='22' color='#{DARK_BLUE.hexval()[2:]}'>"
                    f"REQUEST FOR QUOTATION</font></b><br/><br/>"
                    f"<font size='10' color='#555555'>"
                    f"<b>RFQ No:</b> {rfq.rfq_number}</font>",
                    ParagraphStyle(
                        "RFQTitle", alignment=TA_RIGHT, parent=styles["Normal"]
                    ),
                ),
            ]
        ]

        header_table = Table(header_data, colWidths=[90 * mm, 85 * mm])
        header_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(header_table)
        story.append(HRFlowable(width="100%", thickness=3, color=GOLD))
        story.append(Spacer(1, 8 * mm))

        # ── Section: Requestor & Vendor Info Side-By-Side ─────────────────
        def info_para(label: str, value: str) -> Paragraph:
            return Paragraph(
                f"<font size='8' color='#555555'><b>{label}:</b></font> "
                f"<font size='9'>{value or '—'}</font>",
                styles["Normal"],
            )

        left_col = [
            Paragraph(
                "<b><font size='10' color='#1B3A5C'>REQUESTOR DETAILS</font></b>",
                styles["Normal"],
            ),
            Spacer(1, 3 * mm),
            info_para("Company", company_name),
            info_para("Requester", pr.requester_name),
            info_para("Email", company_email),
            info_para("Phone", company_phone),
            info_para("Issue Date", datetime.utcnow().strftime("%d %b %Y")),
            info_para(
                "Quote Due By",
                rfq.quotation_due_date.strftime("%d %b %Y")
                if rfq.quotation_due_date
                else "—",
            ),
        ]

        right_col = [
            Paragraph(
                "<b><font size='10' color='#1B3A5C'>VENDOR DETAILS</font></b>",
                styles["Normal"],
            ),
            Spacer(1, 3 * mm),
            info_para("Vendor Name", vendor.name),
            info_para("Contact", vendor.contact_name),
            info_para("Email", vendor.email),
            info_para("Phone", vendor.phone),
            info_para("Country", vendor.country),
            info_para("Address", vendor.address),
        ]

        party_table = Table(
            [[left_col, right_col]],
            colWidths=[87 * mm, 87 * mm],
        )
        party_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BACKGROUND", (0, 0), (0, 0), LIGHT_GRAY),
                    ("BACKGROUND", (1, 0), (1, 0), colors.white),
                    ("BOX", (0, 0), (0, 0), 0.5, MID_GRAY),
                    ("BOX", (1, 0), (1, 0), 0.5, MID_GRAY),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        story.append(party_table)
        story.append(Spacer(1, 8 * mm))

        # ── Section: Reference Info ───────────────────────────────────────
        story.append(
            Paragraph(
                "<b><font size='10' color='#1B3A5C'>PROCUREMENT REFERENCE</font></b>",
                styles["Normal"],
            )
        )
        story.append(HRFlowable(width="100%", thickness=1, color=GOLD))
        story.append(Spacer(1, 3 * mm))

        ref_data = [
            ["PR Reference", "Product", "Required Date"],
            [
                pr.pr_number,
                f"{product.code} – {product.name}",
                pr.requested_date.strftime("%d %b %Y")
                if isinstance(pr.requested_date, date)
                else str(pr.requested_date),
            ],
        ]
        ref_table = Table(ref_data, colWidths=[58 * mm, 80 * mm, 37 * mm])
        ref_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("FONTSIZE", (0, 1), (-1, 1), 9),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
                    ("GRID", (0, 0), (-1, -1), 0.4, MID_GRAY),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        story.append(ref_table)
        story.append(Spacer(1, 8 * mm))

        # ── Section: Material Details Table ──────────────────────────────
        story.append(
            Paragraph(
                "<b><font size='10' color='#1B3A5C'>MATERIAL REQUIREMENTS</font></b>",
                styles["Normal"],
            )
        )
        story.append(HRFlowable(width="100%", thickness=1, color=GOLD))
        story.append(Spacer(1, 3 * mm))

        mat_headers = ["Item", "Material Code", "Description", "Qty", "UoM", "Unit Price", "Total"]
        mat_row = [
            "1",
            material.code,
            material.name,
            str(pr.quantity),
            pr.unit_of_measure,
            "____________",
            "____________",
        ]

        mat_table = Table(
            [mat_headers, mat_row],
            colWidths=[12 * mm, 28 * mm, 55 * mm, 18 * mm, 16 * mm, 22 * mm, 22 * mm],
        )
        mat_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8),
                    ("FONTSIZE", (0, 1), (-1, 1), 9),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("ALIGN", (2, 0), (2, -1), "LEFT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT_GRAY, colors.white]),
                    ("GRID", (0, 0), (-1, -1), 0.4, MID_GRAY),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        story.append(mat_table)
        story.append(Spacer(1, 8 * mm))

        # ── Section: Vendor Instructions ─────────────────────────────────
        story.append(
            Paragraph(
                "<b><font size='10' color='#1B3A5C'>INSTRUCTIONS TO VENDOR</font></b>",
                styles["Normal"],
            )
        )
        story.append(HRFlowable(width="100%", thickness=1, color=GOLD))
        story.append(Spacer(1, 3 * mm))

        instructions = [
            "1. Please review the material specifications above and provide a competitive quotation.",
            f"2. Your quotation must be received no later than "
            f"<b>{rfq.quotation_due_date.strftime('%d %b %Y') if rfq.quotation_due_date else '—'}</b>.",
            "3. Pricing must include unit price, total price, currency, and applicable taxes.",
            "4. Please indicate lead time, payment terms, and delivery terms (Incoterms).",
            "5. Quotations received after the due date may not be considered.",
            "6. All questions should be directed to the contact details listed above.",
        ]

        instruction_style = ParagraphStyle(
            "Instruction",
            parent=styles["Normal"],
            fontSize=9,
            leading=14,
            spaceAfter=3,
        )
        for line in instructions:
            story.append(Paragraph(line, instruction_style))

        story.append(Spacer(1, 6 * mm))

        # ── Section: Notes (if any) ───────────────────────────────────────
        if rfq.notes or pr.notes:
            story.append(
                Paragraph(
                    "<b><font size='10' color='#1B3A5C'>ADDITIONAL NOTES</font></b>",
                    styles["Normal"],
                )
            )
            story.append(HRFlowable(width="100%", thickness=1, color=GOLD))
            story.append(Spacer(1, 3 * mm))

            notes_box_data = [[rfq.notes or pr.notes or ""]]
            notes_box = Table(notes_box_data, colWidths=[175 * mm])
            notes_box.setStyle(
                TableStyle(
                    [
                        ("BOX", (0, 0), (-1, -1), 0.5, MID_GRAY),
                        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GRAY),
                        ("LEFTPADDING", (0, 0), (-1, -1), 8),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                        ("TOPPADDING", (0, 0), (-1, -1), 8),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ]
                )
            )
            story.append(notes_box)
            story.append(Spacer(1, 6 * mm))

        # ── Section: Signature Block ──────────────────────────────────────
        story.append(Spacer(1, 10 * mm))
        sig_data = [
            [
                Paragraph(
                    "<b>Authorized by:</b><br/><br/><br/>"
                    "<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
                    "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u><br/>"
                    f"<font size='8'>{pr.requester_name}<br/>{company_name}<br/>"
                    f"{datetime.utcnow().strftime('%d %b %Y')}</font>",
                    styles["Normal"],
                ),
                Paragraph(
                    "<b>Vendor Acknowledgment:</b><br/><br/><br/>"
                    "<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
                    "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u><br/>"
                    "<font size='8'>Vendor Representative<br/>Signature &amp; Stamp</font>",
                    styles["Normal"],
                ),
            ]
        ]
        sig_table = Table(sig_data, colWidths=[87 * mm, 87 * mm])
        sig_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(sig_table)

        return story

    @staticmethod
    def _draw_footer(canvas, doc) -> None:
        """Draw the page footer on every page."""
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(colors.HexColor("#888888"))
        canvas.drawString(
            18 * mm,
            12 * mm,
            "This document is computer-generated and does not require a physical signature unless stated otherwise.",
        )
        canvas.drawRightString(
            A4[0] - 18 * mm,
            12 * mm,
            f"Generated: {datetime.utcnow().strftime('%d %b %Y %H:%M UTC')}",
        )
        canvas.setStrokeColor(colors.HexColor("#CCCCCC"))
        canvas.setLineWidth(0.5)
        canvas.line(18 * mm, 16 * mm, A4[0] - 18 * mm, 16 * mm)
        canvas.restoreState()
