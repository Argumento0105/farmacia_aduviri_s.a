"""Formulario del CRUD de categorías."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

CATEGORY_ICONS = [
    ("pill", "Medicamento / píldora"),
    ("capsule", "Cápsula / suplemento"),
    ("heart", "Corazón / cuidado personal"),
    ("baby", "Bebé"),
    ("activity", "Equipo / monitoreo"),
    ("first-aid", "Primeros auxilios"),
    ("shield", "Protección"),
    ("sun", "Solar / bienestar"),
    ("droplet", "Gota / higiene"),
    ("stethoscope", "Consulta médica"),
    ("thermometer", "Temperatura"),
    ("star", "Destacado"),
    ("package", "Producto general"),
]


class CategoryForm(FlaskForm):
    name = StringField(
        "Nombre de la categoría",
        validators=[
            DataRequired(message="Ingresa el nombre de la categoría."),
            Length(min=2, max=80),
        ],
        render_kw={"placeholder": "Ej. Medicamentos"},
    )
    description = TextAreaField(
        "Descripción",
        validators=[Optional(), Length(max=220)],
        render_kw={
            "rows": 3,
            "placeholder": "Breve descripción que verá el cliente en la tienda.",
        },
    )
    icon = SelectField(
        "Icono de la categoría",
        choices=CATEGORY_ICONS,
        validators=[DataRequired()],
        default="pill",
    )
    sort_order = IntegerField(
        "Orden en el menú",
        validators=[Optional(), NumberRange(min=0)],
        default=0,
        render_kw={"placeholder": "0"},
    )
    is_active = BooleanField("Categoría activa en la tienda", default=True)
