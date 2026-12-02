"""Formulario del CRUD de clientes."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, PasswordField, SelectField, StringField
from wtforms.validators import DataRequired, Email, Length, Optional


class CustomerForm(FlaskForm):
    full_name = StringField(
        "Nombre completo",
        validators=[DataRequired(message="Ingresa el nombre."), Length(min=3, max=120)],
        render_kw={"placeholder": "Ej. María Quispe Mamani"},
    )
    email = EmailField(
        "Correo electrónico",
        validators=[
            DataRequired(message="Ingresa el correo."),
            Email(message="Correo no válido."),
            Length(max=160),
        ],
        render_kw={"placeholder": "cliente@ejemplo.com"},
    )
    phone = StringField(
        "Celular",
        validators=[Optional(), Length(max=30)],
        render_kw={"placeholder": "Ej. 71234567"},
    )
    address = StringField(
        "Dirección",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Zona, calle y número"},
    )
    role = SelectField(
        "Rol",
        choices=[("customer", "Cliente"), ("admin", "Administrador")],
        validators=[DataRequired()],
        default="customer",
    )
    password = PasswordField(
        "Contraseña",
        validators=[Optional(), Length(min=8, message="Usa al menos 8 caracteres.")],
        render_kw={
            "placeholder": "Mínimo 8 caracteres (dejar vacío para no cambiar)",
            "autocomplete": "new-password",
        },
    )
    is_active = BooleanField("Cuenta activa", default=True)
