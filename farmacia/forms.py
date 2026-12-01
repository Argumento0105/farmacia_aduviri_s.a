"""Formularios WTForms con validación y protección CSRF."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    DecimalField,
    EmailField,
    IntegerField,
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
    NumberRange,
    Optional,
    ValidationError,
)

from .models import ORDER_STATUSES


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


class ProductForm(FlaskForm):
    name = StringField(
        "Nombre del producto",
        validators=[DataRequired(message="Ingresa el nombre."), Length(min=3, max=160)],
        render_kw={"placeholder": "Ej. Paracetamol 500 mg"},
    )
    sku = StringField(
        "Código / SKU",
        validators=[DataRequired(message="Ingresa un código."), Length(min=3, max=30)],
        render_kw={"placeholder": "Ej. MED-001"},
    )
    category_id = SelectField(
        "Categoría",
        coerce=int,
        validators=[DataRequired(message="Selecciona una categoría.")],
    )
    laboratory = StringField("Laboratorio", validators=[Optional(), Length(max=100)])
    presentation = StringField(
        "Presentación",
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "Ej. Caja x 20 tabletas"},
    )
    description = TextAreaField("Descripción", validators=[Optional(), Length(max=2000)])
    price = DecimalField(
        "Precio de venta (Bs.)",
        places=2,
        validators=[DataRequired(message="Ingresa el precio."), NumberRange(min=0.01)],
    )
    compare_at_price = DecimalField(
        "Precio anterior (Bs.)",
        places=2,
        validators=[Optional(), NumberRange(min=0)],
    )
    stock = IntegerField(
        "Stock actual",
        validators=[DataRequired(message="Ingresa el stock."), NumberRange(min=0)],
    )
    min_stock = IntegerField(
        "Stock mínimo",
        validators=[DataRequired(message="Ingresa el stock mínimo."), NumberRange(min=0)],
        default=10,
    )
    expiry_date = DateField(
        "Fecha de vencimiento",
        validators=[Optional()],
        format="%Y-%m-%d",
    )
    requires_prescription = BooleanField("Requiere receta médica")
    is_featured = BooleanField("Mostrar en destacados")
    is_active = BooleanField("Producto activo en la tienda", default=True)

    def validate_compare_at_price(self, field) -> None:
        if field.data and self.price.data and field.data <= self.price.data:
            raise ValidationError("El precio anterior debe ser mayor al precio de venta.")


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


class StockAdjustForm(FlaskForm):
    quantity = IntegerField(
        "Cantidad",
        validators=[DataRequired(message="Indica la cantidad.")],
        render_kw={"placeholder": "Ej. 20 o -5", "class": "input input--compact"},
    )
    reason = SelectField(
        "Motivo",
        choices=[
            ("Compra a proveedor", "Compra a proveedor"),
            ("Devolución", "Devolución"),
            ("Ajuste de inventario", "Ajuste de inventario"),
            ("Producto vencido", "Producto vencido"),
            ("Otro", "Otro"),
        ],
        validators=[DataRequired()],
        render_kw={"class": "input input--compact"},
    )
    note = StringField(
        "Nota",
        validators=[Optional(), Length(max=220)],
        render_kw={"placeholder": "Detalle opcional", "class": "input input--compact"},
    )


class OrderStatusForm(FlaskForm):
    status = SelectField(
        "Estado del pedido",
        choices=[(key, value["label"]) for key, value in ORDER_STATUSES.items()],
        validators=[DataRequired()],
    )
