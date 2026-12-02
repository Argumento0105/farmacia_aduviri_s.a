"""Formulario del CRUD de pedidos."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from ...models import ORDER_STATUSES


class OrderAdminForm(FlaskForm):
    user_id = SelectField(
        "Cliente",
        coerce=int,
        validators=[DataRequired(message="Selecciona un cliente.")],
    )
    status = SelectField(
        "Estado",
        choices=[(key, value["label"]) for key, value in ORDER_STATUSES.items()],
        validators=[DataRequired()],
        default="pendiente",
    )
    payment_method = SelectField(
        "Método de pago",
        choices=[
            ("efectivo", "Efectivo contra entrega"),
            ("qr", "Transferencia QR"),
            ("tarjeta", "Tarjeta de débito/crédito"),
        ],
        validators=[DataRequired()],
        default="efectivo",
    )
    delivery_city = SelectField(
        "Ciudad / zona",
        choices=[("El Alto", "El Alto"), ("La Paz", "La Paz"), ("Viacha", "Viacha")],
        validators=[DataRequired()],
        default="El Alto",
    )
    delivery_address = StringField(
        "Dirección de entrega",
        validators=[DataRequired(message="Ingresa la dirección."), Length(min=6, max=240)],
    )
    delivery_reference = StringField(
        "Referencia",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Ej. frente a la plaza, portón verde"},
    )
    contact_phone = StringField(
        "Celular de contacto",
        validators=[DataRequired(message="Ingresa un celular."), Length(min=7, max=30)],
    )
    notes = TextAreaField(
        "Notas",
        validators=[Optional(), Length(max=500)],
        render_kw={"rows": 3},
    )
    prescription_confirmed = BooleanField("El cliente presentará receta médica")
