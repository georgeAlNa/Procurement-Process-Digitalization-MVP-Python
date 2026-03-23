"""
Purchase Request WTForms.

All form validation for PR creation and approval/rejection
actions is handled here, keeping routes thin and clean.
"""

from __future__ import annotations
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    FloatField,
    DateField,
    TextAreaField,
    SelectField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class PurchaseRequestForm(FlaskForm):
    """Form for creating a new Purchase Request."""

    product_id = SelectField(
        "Product",
        coerce=int,
        validators=[DataRequired(message="Please select a product.")],
    )
    material_id = SelectField(
        "Raw Material",
        coerce=int,
        validators=[DataRequired(message="Please select a raw material.")],
    )
    quantity = FloatField(
        "Quantity",
        validators=[
            DataRequired(message="Quantity is required."),
            NumberRange(min=0.001, message="Quantity must be greater than zero."),
        ],
    )
    unit_of_measure = SelectField(
        "Unit of Measure",
        choices=[
            ("KG", "KG – Kilogram"),
            ("TON", "TON – Metric Ton"),
            ("PCS", "PCS – Pieces"),
            ("LTR", "LTR – Litre"),
            ("MTR", "MTR – Metre"),
            ("SET", "SET – Set"),
        ],
        validators=[DataRequired()],
    )
    requested_date = DateField(
        "Required Date",
        validators=[DataRequired(message="Required date is needed.")],
    )
    requester_name = StringField(
        "Requester Name",
        validators=[
            DataRequired(message="Requester name is required."),
            Length(max=200),
        ],
    )
    notes = TextAreaField(
        "Notes (Optional)",
        validators=[Optional(), Length(max=2000)],
    )
    submit = SubmitField("Submit Purchase Request")


class ApprovalForm(FlaskForm):
    """Form for a manager to approve a PR."""

    approved_by = StringField(
        "Manager Name",
        validators=[
            DataRequired(message="Please enter the approving manager's name."),
            Length(max=200),
        ],
    )
    submit = SubmitField("Approve PR")


class RejectionForm(FlaskForm):
    """Form for a manager to reject a PR."""

    rejection_reason = TextAreaField(
        "Reason for Rejection",
        validators=[
            DataRequired(message="Please provide a reason for rejection."),
            Length(max=1000),
        ],
    )
    submit = SubmitField("Reject PR")
