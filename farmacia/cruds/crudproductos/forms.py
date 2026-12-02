"""Formulario del CRUD de productos."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    DecimalField,
    IntegerField,
    SelectField,
    StringField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Optional,
    URL,
    ValidationError,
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
    supplier_id = SelectField(
        "Proveedor",
        coerce=int,
        validators=[Optional()],
    )
    image_url = StringField(
        "Imagen del producto (URL)",
        validators=[
            Optional(),
            Length(max=500),
            URL(message="Ingresa una URL válida, por ejemplo https://..."),
        ],
        render_kw={"placeholder": "https://ejemplo.com/producto.jpg"},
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
