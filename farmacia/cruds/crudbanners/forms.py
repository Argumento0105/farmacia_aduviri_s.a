"""Formulario del CRUD del carrusel."""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, StringField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, URL


class BannerForm(FlaskForm):
    title = StringField(
        "Título",
        validators=[DataRequired(message="Ingresa el título."), Length(min=3, max=140)],
        render_kw={"placeholder": "Ej. Tu salud, primero"},
    )
    subtitle = StringField(
        "Subtítulo",
        validators=[Optional(), Length(max=240)],
        render_kw={"placeholder": "Texto breve que acompaña al título"},
    )
    image_url = StringField(
        "Imagen del banner (URL)",
        validators=[
            Optional(),
            Length(max=500),
            URL(message="Ingresa una URL válida, por ejemplo https://..."),
        ],
        render_kw={"placeholder": "https://ejemplo.com/farmacia.jpg"},
    )
    link_url = StringField(
        "Enlace del botón",
        validators=[Optional(), Length(max=300)],
        render_kw={"placeholder": "Ej. /catalogo o https://..."},
    )
    cta_label = StringField(
        "Texto del botón",
        validators=[Optional(), Length(max=60)],
        render_kw={"placeholder": "Ej. Comprar ahora"},
    )
    sort_order = IntegerField(
        "Orden",
        validators=[Optional(), NumberRange(min=0)],
        default=0,
        render_kw={"placeholder": "0"},
    )
    is_active = BooleanField("Banner visible en la tienda", default=True)
