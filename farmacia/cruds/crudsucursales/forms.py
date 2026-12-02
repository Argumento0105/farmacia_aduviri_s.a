"""Formulario del CRUD de sucursales."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, StringField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class BranchForm(FlaskForm):
    name = StringField(
        "Nombre de la sucursal",
        validators=[DataRequired(message="Ingresa el nombre."), Length(min=3, max=120)],
        render_kw={"placeholder": "Ej. Sucursal Ceja de El Alto"},
    )
    address = StringField(
        "Dirección",
        validators=[DataRequired(message="Ingresa la dirección."), Length(min=5, max=220)],
        render_kw={"placeholder": "Av. 6 de Marzo N.º 1450, El Alto"},
    )
    phone = StringField(
        "Teléfono",
        validators=[Optional(), Length(max=30)],
        render_kw={"placeholder": "Ej. 71234567"},
    )
    schedule = StringField(
        "Horario de atención",
        validators=[Optional(), Length(max=140)],
        render_kw={"placeholder": "Ej. Lun. a Dom. · 08:00 a 22:00"},
    )
    manager_name = StringField(
        "Responsable",
        validators=[Optional(), Length(max=120)],
        render_kw={"placeholder": "Ej. Lic. Ana Pérez"},
    )
    notes = StringField(
        "Notas",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Referencias o servicios disponibles"},
    )
    sort_order = IntegerField(
        "Orden",
        validators=[Optional(), NumberRange(min=0)],
        default=0,
    )
    is_active = BooleanField("Sucursal abierta", default=True)
