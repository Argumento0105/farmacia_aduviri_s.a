"""Formulario del CRUD de reseñas."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class ReviewForm(FlaskForm):
    product_id = SelectField(
        "Producto",
        coerce=int,
        validators=[DataRequired(message="Selecciona un producto.")],
    )
    author_name = StringField(
        "Autor de la reseña",
        validators=[DataRequired(message="Ingresa el autor."), Length(min=3, max=120)],
        render_kw={"placeholder": "Ej. María Quispe"},
    )
    rating = SelectField(
        "Calificación",
        choices=[(value, f"{value} estrella{'s' if value > 1 else ''}") for value in range(5, 0, -1)],
        coerce=int,
        validators=[DataRequired()],
        default=5,
    )
    comment = TextAreaField(
        "Comentario",
        validators=[Optional(), Length(max=1000)],
        render_kw={"rows": 4, "placeholder": "Opinión del cliente sobre el producto."},
    )
    is_visible = BooleanField("Mostrar en la tienda", default=True)
