"""CRUD de productos."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import func, or_, select

from ...extensions import db
from ...models import Category, Product, Supplier
from ...utils import unique_slug
from ..common import admin_guard, paginate

bp = Blueprint("crudproductos", __name__, url_prefix="/admin/productos")


@bp.before_request
def _guard():
    return admin_guard()


def _categories() -> list[Category]:
    return list(
        db.session.scalars(
            select(Category).order_by(Category.sort_order, Category.name)
        ).all()
    )


def _suppliers() -> list[Supplier]:
    return list(db.session.scalars(select(Supplier).order_by(Supplier.name)).all())


def _configure(form) -> None:
    form.category_id.choices = [(category.id, category.name) for category in _categories()]
    form.supplier_id.choices = [(0, "Sin proveedor")] + [
        (supplier.id, supplier.name) for supplier in _suppliers()
    ]


def _sku_exists(sku: str, product_id: int | None = None) -> bool:
    stmt = select(Product.id).where(Product.sku == sku)
    if product_id:
        stmt = stmt.where(Product.id != product_id)
    return db.session.scalar(stmt) is not None


def _apply(product: Product, form) -> None:
    form.populate_obj(product)
    product.name = form.name.data.strip()
    product.sku = form.sku.data.strip().upper()
    product.supplier_id = form.supplier_id.data or None
    product.image_url = (form.image_url.data or "").strip() or None
    product.laboratory = (form.laboratory.data or "").strip() or None
    product.presentation = (form.presentation.data or "").strip() or None
    product.description = (form.description.data or "").strip() or None
    product.slug = unique_slug(Product, product.name, product.id)
    product.compare_at_price = form.compare_at_price.data or None


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    category_id = request.args.get("categoria", type=int)
    status = (request.args.get("estado") or "").strip()

    stmt = select(Product)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(term),
                Product.sku.ilike(term),
                Product.laboratory.ilike(term),
            )
        )
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)
    if status == "activos":
        stmt = stmt.where(Product.is_active.is_(True))
    elif status == "inactivos":
        stmt = stmt.where(Product.is_active.is_(False))
    elif status == "bajo":
        stmt = stmt.where(Product.stock > 0, Product.stock <= Product.min_stock)
    elif status == "agotados":
        stmt = stmt.where(Product.stock <= 0)

    pagination = paginate(stmt.order_by(Product.created_at.desc()))

    rows = []
    for product in pagination.items:
        rows.append(
            {
                "cells": [
                    {
                        "kind": "media",
                        "title": product.name,
                        "sub": f"{product.sku} · {product.laboratory or 'Sin laboratorio'}",
                        "image": product.image_url,
                        "icon": product.category.icon if product.category else "pill",
                    },
                    {"kind": "text", "value": product.category_name, "muted": True},
                    {"kind": "money", "value": product.price},
                    {"kind": "text", "value": f"{product.stock} und. · mín. {product.min_stock}"},
                    {
                        "kind": "badge",
                        "label": product.stock_status if product.is_active else "Inactivo",
                        "class": product.stock_class if product.is_active else "neutral",
                    },
                ],
                "edit_url": url_for("crudproductos.edit", product_id=product.id),
                "delete_url": url_for("crudproductos.delete", product_id=product.id),
                "delete_confirm": f"¿Eliminar el producto «{product.name}»?",
            }
        )

    filters = [
        {
            "name": "categoria",
            "label": "Categoría",
            "value": category_id or "",
            "options": [{"value": "", "label": "Todas las categorías"}]
            + [{"value": c.id, "label": c.name} for c in _categories()],
        },
        {
            "name": "estado",
            "label": "Estado",
            "value": status,
            "options": [
                {"value": "", "label": "Todos los estados"},
                {"value": "activos", "label": "Activos"},
                {"value": "inactivos", "label": "Inactivos"},
                {"value": "bajo", "label": "Stock bajo"},
                {"value": "agotados", "label": "Agotados"},
            ],
        },
    ]

    return render_template(
        "admin/crud/list.html",
        title="Productos",
        subtitle="Administra el catálogo, precios, imágenes y existencias",
        icon="pill",
        columns=[{"label": "Producto"}, {"label": "Categoría"}, {"label": "Precio"}, {"label": "Stock"}, {"label": "Estado"}],
        rows=rows,
        filters=filters,
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudproductos.create"),
        create_label="Nuevo producto",
        read_label="producto",
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    from .forms import ProductForm

    form = ProductForm()
    _configure(form)
    if form.validate_on_submit():
        sku = form.sku.data.strip().upper()
        if _sku_exists(sku):
            form.sku.errors.append("Ya existe un producto con ese código.")
        else:
            product = Product()
            _apply(product, form)
            db.session.add(product)
            db.session.commit()
            flash(f"Producto «{product.name}» registrado correctamente.", "success")
            return redirect(url_for("crudproductos.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nuevo producto",
        subtitle="Registra un nuevo artículo en el catálogo.",
        icon="pill",
        is_new=True,
        back_url=url_for("crudproductos.index"),
        sections=[
            {
                "title": "Información general",
                "subtitle": "Datos que verá el cliente en la tienda.",
                "fields": [
                    "name", "sku", "category_id", "supplier_id", "image_url",
                    "laboratory", "presentation", "description",
                ],
            },
            {
                "title": "Precios e inventario",
                "subtitle": "Controla el precio de venta y las existencias.",
                "fields": ["price", "compare_at_price", "stock", "min_stock", "expiry_date"],
            },
            {
                "title": "Visibilidad",
                "subtitle": "Cómo se muestra el producto en la tienda.",
                "fields": ["is_active", "is_featured", "requires_prescription"],
            },
        ],
        preview_field="image_url",
    )


@bp.route("/<int:product_id>/editar", methods=["GET", "POST"])
def edit(product_id: int):
    from .forms import ProductForm

    product = db.session.get(Product, product_id)
    if not product:
        abort(404)

    form = ProductForm(obj=product)
    _configure(form)
    if request.method == "GET":
        form.supplier_id.data = product.supplier_id or 0

    if form.validate_on_submit():
        sku = form.sku.data.strip().upper()
        if _sku_exists(sku, product.id):
            form.sku.errors.append("Ya existe otro producto con ese código.")
        else:
            _apply(product, form)
            db.session.commit()
            flash(f"Producto «{product.name}» actualizado.", "success")
            return redirect(url_for("crudproductos.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar producto",
        subtitle=f"Actualiza la información de {product.name}.",
        icon="pill",
        is_new=False,
        record=product,
        back_url=url_for("crudproductos.index"),
        sections=[
            {
                "title": "Información general",
                "subtitle": "Datos que verá el cliente en la tienda.",
                "fields": [
                    "name", "sku", "category_id", "supplier_id", "image_url",
                    "laboratory", "presentation", "description",
                ],
            },
            {
                "title": "Precios e inventario",
                "subtitle": "Controla el precio de venta y las existencias.",
                "fields": ["price", "compare_at_price", "stock", "min_stock", "expiry_date"],
            },
            {
                "title": "Visibilidad",
                "subtitle": "Cómo se muestra el producto en la tienda.",
                "fields": ["is_active", "is_featured", "requires_prescription"],
            },
        ],
        preview_field="image_url",
        meta=[
            ("Slug", product.slug),
            ("Proveedor", product.supplier_name),
            ("Stock", f"{product.stock} unidades"),
            ("Creado", product.created_at.strftime("%d/%m/%Y")),
        ],
        detail_url=url_for("main.product_detail", slug=product.slug),
    )


@bp.route("/<int:product_id>/eliminar", methods=["POST"])
def delete(product_id: int):
    product = db.session.get(Product, product_id)
    if not product:
        abort(404)

    if product.order_items:
        flash(
            "No se puede eliminar un producto con pedidos asociados. Desactívalo para ocultarlo de la tienda.",
            "warning",
        )
    else:
        db.session.delete(product)
        db.session.commit()
        flash(f"Producto «{product.name}» eliminado.", "info")
    return redirect(url_for("crudproductos.index"))
