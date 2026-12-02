"""Formularios WTForms con validación y protección CSRF."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    EmailField,
    PasswordField,
    SelectField,
    StringField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    ValidationError,
)


class LoginForm(FlaskForm):
    email = EmailField(
        "Correo electrónico",
        validators=[DataRequired(message="Ingresa tu correo."), Email(message="Correo no válido.")],
        render_kw={"placeholder": "tucorreo@ejemplo.com", "autocomplete": "email"},
    )
    password = PasswordField(
        "Contraseña",
        validators=[DataRequired(message="Ingresa tu contraseña.")],
        render_kw={"placeholder": "Tu contraseña", "autocomplete": "current-password"},
    )
    remember = BooleanField("Recordarme en este dispositivo")


class RegisterForm(FlaskForm):
    full_name = StringField(
        "Nombre completo",
        validators=[DataRequired(message="Ingresa tu nombre."), Length(min=3, max=120)],
        render_kw={"placeholder": "Ej. María Quispe Mamani", "autocomplete": "name"},
    )
    email = EmailField(
        "Correo electrónico",
        validators=[DataRequired(message="Ingresa tu correo."), Email(message="Correo no válido.")],
        render_kw={"placeholder": "tucorreo@ejemplo.com", "autocomplete": "email"},
    )
    phone = StringField(
        "Celular",
        validators=[Optional(), Length(min=7, max=30)],
        render_kw={"placeholder": "Ej. 71234567", "autocomplete": "tel"},
    )
    address = StringField(
        "Dirección de entrega",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Zona, calle y número", "autocomplete": "street-address"},
    )
    password = PasswordField(
        "Contraseña",
        validators=[DataRequired(message="Crea una contraseña."), Length(min=8, message="Usa al menos 8 caracteres.")],
        render_kw={"placeholder": "Mínimo 8 caracteres", "autocomplete": "new-password"},
    )
    confirm_password = PasswordField(
        "Confirmar contraseña",
        validators=[
            DataRequired(message="Confirma tu contraseña."),
            EqualTo("password", message="Las contraseñas no coinciden."),
        ],
        render_kw={"placeholder": "Repite tu contraseña", "autocomplete": "new-password"},
    )
    terms = BooleanField(
        "Acepto los términos y la política de privacidad",
        validators=[DataRequired(message="Debes aceptar los términos para registrarte.")],
    )


class ProfileForm(FlaskForm):
    full_name = StringField(
        "Nombre completo",
        validators=[DataRequired(message="Ingresa tu nombre."), Length(min=3, max=120)],
    )
    email = EmailField(
        "Correo electrónico",
        validators=[DataRequired(message="Ingresa tu correo."), Email(message="Correo no válido.")],
    )
    phone = StringField("Celular", validators=[Optional(), Length(max=30)])
    address = StringField("Dirección de entrega", validators=[Optional(), Length(max=220)])


class CheckoutForm(FlaskForm):
    full_name = StringField(
        "Nombre de quien recibe",
        validators=[DataRequired(message="Ingresa el nombre de quien recibe."), Length(min=3, max=120)],
    )
    contact_phone = StringField(
        "Celular de contacto",
        validators=[DataRequired(message="Ingresa un celular de contacto."), Length(min=7, max=30)],
    )
    delivery_address = StringField(
        "Dirección de entrega",
        validators=[DataRequired(message="Ingresa la dirección de entrega."), Length(min=6, max=240)],
    )
    delivery_city = SelectField(
        "Ciudad / zona",
        choices=[
            ("El Alto", "El Alto"),
            ("La Paz", "La Paz"),
            ("Viacha", "Viacha"),
        ],
        validators=[DataRequired()],
    )
    delivery_reference = StringField(
        "Referencia de ubicación",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Ej. frente a la plaza, portón verde"},
    )
    payment_method = SelectField(
        "Método de pago",
        choices=[
            ("efectivo", "Efectivo contra entrega"),
            ("qr", "Transferencia QR"),
            ("tarjeta", "Tarjeta de débito/crédito"),
        ],
        validators=[DataRequired()],
    )
    notes = TextAreaField(
        "Indicaciones para el pedido",
        validators=[Optional(), Length(max=500)],
        render_kw={"rows": 3, "placeholder": "Ej. llamar al llegar, dejar con portería..."},
    )
    prescription_confirmed = BooleanField(
        "Confirmo que presentaré la receta médica al momento de la entrega."
    )
