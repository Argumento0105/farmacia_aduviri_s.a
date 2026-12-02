"""Formulario del CRUD de proveedores."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional


class SupplierForm(FlaskForm):
    name = StringField(
        "Nombre del proveedor",
        validators=[DataRequired(message="Ingresa el nombre."), Length(min=2, max=120)],
        render_kw={"placeholder": "Ej. Laboratorios Bagó"},
    )
    contact_name = StringField(
        "Persona de contacto",
        validators=[Optional(), Length(max=120)],
        render_kw={"placeholder": "Ej. Lic. Ana Pérez"},
    )
    phone = StringField(
        "Teléfono",
        validators=[Optional(), Length(max=30)],
        render_kw={"placeholder": "Ej. 71234567"},
    )
    email = EmailField(
        "Correo electrónico",
        validators=[Optional(), Email(message="Correo no válido."), Length(max=160)],
        render_kw={"placeholder": "proveedor@ejemplo.com"},
    )
    address = StringField(
        "Dirección",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Ciudad, zona y calle"},
    )
    notes = TextAreaField(
        "Notas",
        validators=[Optional(), Length(max=1000)],
        render_kw={"rows": 3, "placeholder": "Condiciones de compra, plazos de entrega, etc."},
    )
    is_active = BooleanField("Proveedor activo", default=True)
