"""Formulario del CRUD de cupones."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, DateField, DecimalField, IntegerField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, ValidationError


class CouponForm(FlaskForm):
    code = StringField(
        "Código del cupón",
        validators=[DataRequired(message="Ingresa el código."), Length(min=3, max=40)],
        render_kw={"placeholder": "Ej. ADUVIRI10"},
    )
    description = StringField(
        "Descripción",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Ej. 10% en tu primera compra"},
    )
    discount_type = SelectField(
        "Tipo de descuento",
        choices=[("percent", "Porcentaje (%)"), ("fixed", "Monto fijo (Bs.)")],
        validators=[DataRequired()],
        default="percent",
    )
    value = DecimalField(
        "Valor del descuento",
        places=2,
        validators=[DataRequired(message="Ingresa el valor."), NumberRange(min=0.01)],
    )
    min_purchase = DecimalField(
        "Compra mínima (Bs.)",
        places=2,
        validators=[Optional(), NumberRange(min=0)],
        default=0,
    )
    valid_from = DateField("Válido desde", validators=[Optional()], format="%Y-%m-%d")
    valid_until = DateField("Válido hasta", validators=[Optional()], format="%Y-%m-%d")
    max_uses = IntegerField(
        "Usos máximos",
        validators=[Optional(), NumberRange(min=1)],
        render_kw={"placeholder": "Vacío = ilimitado"},
    )
    is_active = BooleanField("Cupón activo", default=True)

    def validate_value(self, field) -> None:
        if self.discount_type.data == "percent" and field.data and field.data > 100:
            raise ValidationError("El porcentaje no puede superar 100%.")
