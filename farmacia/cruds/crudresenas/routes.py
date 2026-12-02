"""CRUD de reseñas de productos."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import or_, select

from ...extensions import db
from ...models import Product, Review
from ..common import admin_guard, paginate

bp = Blueprint("crudresenas", __name__, url_prefix="/admin/resenas")


@bp.before_request
def _guard():
    return admin_guard()


def _configure(form) -> None:
    form.product_id.choices = [
        (product.id, f"{product.name} · {product.sku}")
        for product in db.session.scalars(select(Product).order_by(Product.name)).unique().all()
    ]


def _apply(review: Review, form) -> None:
    review.product_id = form.product_id.data
    review.author_name = form.author_name.data.strip()
    review.rating = form.rating.data
    review.comment = (form.comment.data or "").strip() or None
    review.is_visible = bool(form.is_visible.data)


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()

    stmt = select(Review).join(Product)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(
                Review.author_name.ilike(term),
                Review.comment.ilike(term),
                Product.name.ilike(term),
            )
        )
    if status == "visibles":
        stmt = stmt.where(Review.is_visible.is_(True))
    elif status == "ocultas":
        stmt = stmt.where(Review.is_visible.is_(False))

    pagination = paginate(stmt.order_by(Review.created_at.desc()))

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": review.product.name,
                    "sub": review.product.category_name,
                    "image": review.product.image_url,
                    "icon": review.product.category.icon if review.product.category else "pill",
                },
                {"kind": "text", "value": review.author_name},
                {"kind": "stars", "value": review.rating},
                {"kind": "text", "value": (review.comment or "—")[:90], "muted": True},
                {
                    "kind": "badge",
                    "label": review.status_label,
                    "class": review.status_class,
                },
            ],
            "edit_url": url_for("crudresenas.edit", review_id=review.id),
            "delete_url": url_for("crudresenas.delete", review_id=review.id),
            "delete_confirm": f"¿Eliminar la reseña de {review.author_name}?",
        }
        for review in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Reseñas",
        subtitle="Opiniones de clientes publicadas en las fichas de producto",
        icon="star",
        columns=[
            {"label": "Producto"},
            {"label": "Autor"},
            {"label": "Calificación"},
            {"label": "Comentario"},
            {"label": "Estado"},
        ],
        rows=rows,
        filters=[
            {
                "name": "estado",
                "label": "Estado",
                "value": status,
                "options": [
                    {"value": "", "label": "Todas"},
                    {"value": "visibles", "label": "Visibles"},
                    {"value": "ocultas", "label": "Ocultas"},
                ],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudresenas.create"),
        create_label="Nueva reseña",
        read_label="reseña",
    )


@bp.route("/nueva", methods=["GET", "POST"])
def create():
    from .forms import ReviewForm

    form = ReviewForm()
    _configure(form)
    if form.validate_on_submit():
        review = Review()
        _apply(review, form)
        db.session.add(review)
        db.session.commit()
        flash(f"Reseña de {review.author_name} registrada.", "success")
        return redirect(url_for("crudresenas.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nueva reseña",
        subtitle="Publica una opinión en la ficha de un producto.",
        icon="star",
        is_new=True,
        back_url=url_for("crudresenas.index"),
        sections=[
            {
                "title": "Datos de la reseña",
                "subtitle": "La calificación va de 1 a 5 estrellas.",
                "fields": ["product_id", "author_name", "rating", "comment", "is_visible"],
            }
        ],
    )


@bp.route("/<int:review_id>/editar", methods=["GET", "POST"])
def edit(review_id: int):
    from .forms import ReviewForm

    review = db.session.get(Review, review_id)
    if not review:
        abort(404)

    form = ReviewForm(obj=review)
    _configure(form)
    if form.validate_on_submit():
        _apply(review, form)
        db.session.commit()
        flash("Reseña actualizada.", "success")
        return redirect(url_for("crudresenas.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar reseña",
        subtitle=f"Reseña de {review.author_name}",
        icon="star",
        is_new=False,
        record=review,
        back_url=url_for("crudresenas.index"),
        sections=[
            {
                "title": "Datos de la reseña",
                "subtitle": "La calificación va de 1 a 5 estrellas.",
                "fields": ["product_id", "author_name", "rating", "comment", "is_visible"],
            }
        ],
        meta=[
            ("Producto", review.product.name),
            ("Creada", review.created_at.strftime("%d/%m/%Y")),
        ],
        detail_url=url_for("main.product_detail", slug=review.product.slug),
    )


@bp.route("/<int:review_id>/eliminar", methods=["POST"])
def delete(review_id: int):
    review = db.session.get(Review, review_id)
    if not review:
        abort(404)
    author = review.author_name
    db.session.delete(review)
    db.session.commit()
    flash(f"Reseña de {author} eliminada.", "info")
    return redirect(url_for("crudresenas.index"))
