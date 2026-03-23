"""
RFQ WTForms.

Validation for RFQ creation. The PR is pre-selected from context,
so only the vendor and due-date need to be chosen here.
"""

from __future__ import annotations
from flask_wtf import FlaskForm
from wtforms import SelectField, DateField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Optional, Length


class RFQForm(FlaskForm):
    """Form for creating a new RFQ from an Approved PR."""

    vendor_id = SelectField(
        "Select Vendor",
        coerce=int,
        validators=[DataRequired(message="Please select a vendor.")],
    )
    quotation_due_date = DateField(
        "Quotation Due Date",
        validators=[DataRequired(message="Please set a quotation deadline.")],
    )
    notes = TextAreaField(
        "Additional Instructions for Vendor (Optional)",
        validators=[Optional(), Length(max=2000)],
    )
    submit = SubmitField("Generate RFQ & Download PDF")
