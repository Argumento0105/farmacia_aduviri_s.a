"""CRUD de categorías."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import func, or_, select

from ...extensions import db
from ...models import Category, Product
from ...utils import unique_slug
from ..common import admin_guard, paginate

bp = Blueprint("crudcategorias", __name__, url_prefix="/admin/categorias")


@bp.before_request
def _guard():
    return admin_guard()


def _name_exists(name: str, category_id: int | None = None) -> bool:
    stmt = select(Category.id).where(func.lower(Category.name) == name.strip().lower())
    if category_id:
        stmt = stmt.where(Category.id != category_id)
    return db.session.scalar(stmt) is not None


def _apply(category: Category, form) -> None:
    category.name = form.name.data.strip()
    category.description = (form.description.data or "").strip() or None
    category.icon = form.icon.data or "pill"
    category.sort_order = form.sort_order.data if form.sort_order.data is not None else 0
    category.is_active = bool(form.is_active.data)
    category.slug = unique_slug(Category, category.name, category.id)


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()

    stmt = select(Category)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(or_(Category.name.ilike(term), Category.description.ilike(term)))
    if status == "activas":
        stmt = stmt.where(Category.is_active.is_(True))
    elif status == "inactivas":
        stmt = stmt.where(Category.is_active.is_(False))

    pagination = paginate(stmt.order_by(Category.sort_order, Category.name), per_page=20)
    counts = dict(
        db.session.execute(
            select(Product.category_id, func.count(Product.id)).group_by(Product.category_id)
        ).all()
    )

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": category.name,
                    "sub": category.description or "Sin descripción",
                    "icon": category.icon,
                },
                {"kind": "text", "value": f"{counts.get(category.id, 0)} productos"},
                {"kind": "text", "value": category.sort_order},
                {
                    "kind": "badge",
                    "label": "Activa" if category.is_active else "Inactiva",
                    "class": "success" if category.is_active else "neutral",
                },
            ],
            "edit_url": url_for("crudcategorias.edit", category_id=category.id),
            "delete_url": url_for("crudcategorias.delete", category_id=category.id),
            "delete_confirm": f"¿Eliminar la categoría «{category.name}»?",
        }
        for category in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Categorías",
        subtitle="Organiza el catálogo en categorías visibles para tus clientes",
        icon="tag",
        columns=[{"label": "Categoría"}, {"label": "Productos"}, {"label": "Orden"}, {"label": "Estado"}],
        rows=rows,
        filters=[
            {
                "name": "estado",
                "label": "Estado",
                "value": status,
                "options": [
                    {"value": "", "label": "Todas"},
                    {"value": "activas", "label": "Activas"},
                    {"value": "inactivas", "label": "Inactivas"},
                ],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudcategorias.create"),
        create_label="Nueva categoría",
        read_label="categoría",
    )


@bp.route("/nueva", methods=["GET", "POST"])
def create():
    from .forms import CategoryForm

    form = CategoryForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        if _name_exists(name):
            form.name.errors.append("Ya existe una categoría con ese nombre.")
        else:
            category = Category()
            _apply(category, form)
            db.session.add(category)
            db.session.commit()
            flash(f"Categoría «{category.name}» creada correctamente.", "success")
            return redirect(url_for("crudcategorias.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nueva categoría",
        subtitle="Crea una categoría para organizar el catálogo.",
        icon="tag",
        is_new=True,
        back_url=url_for("crudcategorias.index"),
        sections=[
            {
                "title": "Datos de la categoría",
                "subtitle": "Se mostrará en el menú y en la página de inicio.",
                "fields": ["name", "description", "icon", "sort_order", "is_active"],
            }
        ],
    )


@bp.route("/<int:category_id>/editar", methods=["GET", "POST"])
def edit(category_id: int):
    from .forms import CategoryForm

    category = db.session.get(Category, category_id)
    if not category:
        abort(404)

    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        name = form.name.data.strip()
        if _name_exists(name, category.id):
            form.name.errors.append("Ya existe otra categoría con ese nombre.")
        else:
            _apply(category, form)
            db.session.commit()
            flash(f"Categoría «{category.name}» actualizada.", "success")
            return redirect(url_for("crudcategorias.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar categoría",
        subtitle=f"Actualiza la información de {category.name}.",
        icon="tag",
        is_new=False,
        record=category,
        back_url=url_for("crudcategorias.index"),
        sections=[
            {
                "title": "Datos de la categoría",
                "subtitle": "Se mostrará en el menú y en la página de inicio.",
                "fields": ["name", "description", "icon", "sort_order", "is_active"],
            }
        ],
        meta=[
            ("Slug", category.slug),
            ("Productos", str(len(category.products))),
            ("Creado", category.created_at.strftime("%d/%m/%Y")),
        ],
        detail_url=url_for("main.catalog", categoria=category.slug),
    )


@bp.route("/<int:category_id>/eliminar", methods=["POST"])
def delete(category_id: int):
    category = db.session.get(Category, category_id)
    if not category:
        abort(404)

    if category.products:
        flash(
            "No se puede eliminar una categoría con productos. Reasigna o elimina sus productos primero.",
            "warning",
        )
    else:
        db.session.delete(category)
        db.session.commit()
        flash(f"Categoría «{category.name}» eliminada.", "info")
    return redirect(url_for("crudcategorias.index"))
