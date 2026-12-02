"""Formulario del CRUD de inventario."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, StringField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

MOVEMENT_REASONS = [
    ("Compra a proveedor", "Compra a proveedor"),
    ("Devolución", "Devolución"),
    ("Ajuste de inventario", "Ajuste de inventario"),
    ("Producto vencido", "Producto vencido"),
    ("Venta", "Venta"),
    ("Otro", "Otro"),
]


class MovementForm(FlaskForm):
    product_id = SelectField(
        "Producto",
        coerce=int,
        validators=[DataRequired(message="Selecciona un producto.")],
    )
    movement_type = SelectField(
        "Tipo de movimiento",
        choices=[("entrada", "Entrada (suma stock)"), ("salida", "Salida (resta stock)")],
        validators=[DataRequired()],
        default="entrada",
    )
    quantity = IntegerField(
        "Cantidad",
        validators=[DataRequired(message="Indica la cantidad."), NumberRange(min=1)],
        render_kw={"placeholder": "Ej. 20"},
    )
    reason = SelectField(
        "Motivo",
        choices=MOVEMENT_REASONS,
        validators=[DataRequired()],
    )
    note = StringField(
        "Nota",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Detalle opcional"},
    )
