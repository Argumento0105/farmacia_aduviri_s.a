"""CRUD de movimientos de inventario."""
from __future__ import annotations

from datetime import date, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import or_, select

from ...extensions import db
from ...models import Product, StockMovement
from ..common import admin_guard, paginate

bp = Blueprint("crudinventario", __name__, url_prefix="/admin/inventario")


@bp.before_request
def _guard():
    return admin_guard()


def _products() -> list[Product]:
    return list(
        db.session.scalars(select(Product).order_by(Product.name)).unique().all()
    )


def _configure(form) -> None:
    form.product_id.choices = [
        (product.id, f"{product.name} · stock {product.stock}")
        for product in _products()
    ]


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    kind = (request.args.get("tipo") or "").strip()
    state = (request.args.get("estado") or "").strip()

    stmt = select(StockMovement).join(Product)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(term),
                Product.sku.ilike(term),
                StockMovement.reason.ilike(term),
                StockMovement.note.ilike(term),
            )
        )
    if kind == "entrada":
        stmt = stmt.where(StockMovement.quantity_change > 0)
    elif kind == "salida":
        stmt = stmt.where(StockMovement.quantity_change < 0)
    if state == "bajo":
        stmt = stmt.where(Product.stock > 0, Product.stock <= Product.min_stock)
    elif state == "agotados":
        stmt = stmt.where(Product.stock <= 0)
    elif state == "vencer":
        stmt = stmt.where(
            Product.expiry_date.is_not(None),
            Product.expiry_date <= date.today() + timedelta(days=30),
        )

    pagination = paginate(stmt.order_by(StockMovement.created_at.desc()))

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": movement.product.name,
                    "sub": movement.product.sku,
                    "image": movement.product.image_url,
                    "icon": movement.product.category.icon if movement.product.category else "boxes",
                },
                {
                    "kind": "badge",
                    "label": f"{movement.movement_label} {movement.quantity_change:+d}",
                    "class": "success" if movement.quantity_change >= 0 else "danger",
                },
                {"kind": "text", "value": movement.reason},
                {"kind": "text", "value": movement.note or "—", "muted": True},
                {"kind": "text", "value": movement.product.stock},
                {"kind": "date", "value": movement.created_at},
            ],
            "edit_url": url_for("crudinventario.edit", movement_id=movement.id),
            "delete_url": url_for("crudinventario.delete", movement_id=movement.id),
            "delete_confirm": (
                "¿Eliminar este movimiento? El stock del producto se ajustará automáticamente."
            ),
        }
        for movement in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Inventario",
        subtitle="Registra entradas, salidas y ajustes con trazabilidad completa",
        icon="boxes",
        columns=[
            {"label": "Producto"},
            {"label": "Movimiento"},
            {"label": "Motivo"},
            {"label": "Nota"},
            {"label": "Stock actual"},
            {"label": "Fecha"},
        ],
        rows=rows,
        filters=[
            {
                "name": "tipo",
                "label": "Tipo",
                "value": kind,
                "options": [
                    {"value": "", "label": "Todos los movimientos"},
                    {"value": "entrada", "label": "Entradas"},
                    {"value": "salida", "label": "Salidas"},
                ],
            },
            {
                "name": "estado",
                "label": "Estado del producto",
                "value": state,
                "options": [
                    {"value": "", "label": "Todos los productos"},
                    {"value": "bajo", "label": "Stock bajo"},
                    {"value": "agotados", "label": "Agotados"},
                    {"value": "vencer", "label": "Por vencer (30 días)"},
                ],
            },
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudinventario.create"),
        create_label="Nuevo movimiento",
        read_label="movimiento",
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    from .forms import MovementForm

    form = MovementForm()
    _configure(form)
    if form.validate_on_submit():
        product = db.session.get(Product, form.product_id.data)
        if not product:
            form.product_id.errors.append("El producto seleccionado no existe.")
        else:
            signed = form.quantity.data if form.movement_type.data == "entrada" else -form.quantity.data
            if product.stock + signed < 0:
                flash("El movimiento dejaría el stock en negativo.", "danger")
            else:
                movement = StockMovement(
                    product_id=product.id,
                    user_id=current_user.id,
                    quantity_change=signed,
                    reason=form.reason.data,
                    note=(form.note.data or "").strip() or None,
                )
                product.stock += signed
                db.session.add(movement)
                db.session.commit()
                flash(
                    f"Movimiento registrado. Stock de «{product.name}»: {product.stock}.",
                    "success",
                )
                return redirect(url_for("crudinventario.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nuevo movimiento",
        subtitle="Registra una entrada o salida de inventario.",
        icon="boxes",
        is_new=True,
        back_url=url_for("crudinventario.index"),
        sections=[
            {
                "title": "Datos del movimiento",
                "subtitle": "El stock del producto se actualizará automáticamente.",
                "fields": ["product_id", "movement_type", "quantity", "reason", "note"],
            }
        ],
    )


@bp.route("/<int:movement_id>/editar", methods=["GET", "POST"])
def edit(movement_id: int):
    from .forms import MovementForm

    movement = db.session.get(StockMovement, movement_id)
    if not movement:
        abort(404)

    form = MovementForm(obj=movement)
    _configure(form)
    if request.method == "GET":
        form.movement_type.data = "entrada" if movement.quantity_change >= 0 else "salida"
        form.quantity.data = abs(movement.quantity_change)

    if form.validate_on_submit():
        product = db.session.get(Product, form.product_id.data)
        signed = form.quantity.data if form.movement_type.data == "entrada" else -form.quantity.data
        if not product:
            form.product_id.errors.append("El producto seleccionado no existe.")
        else:
            old_product = movement.product
            if old_product.id == product.id:
                available = product.stock - movement.quantity_change
            else:
                available = product.stock
            if available + signed < 0:
                flash("El cambio dejaría el stock en negativo.", "danger")
            else:
                old_product.stock -= movement.quantity_change
                product.stock += signed
                movement.product_id = product.id
                movement.quantity_change = signed
                movement.reason = form.reason.data
                movement.note = (form.note.data or "").strip() or None
                db.session.commit()
                flash("Movimiento actualizado y stock recalculado.", "success")
                return redirect(url_for("crudinventario.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar movimiento",
        subtitle=f"Movimiento #{movement.id} · {movement.product.name}",
        icon="boxes",
        is_new=False,
        record=movement,
        back_url=url_for("crudinventario.index"),
        sections=[
            {
                "title": "Datos del movimiento",
                "subtitle": "Al guardar se revierte el efecto anterior y se aplica el nuevo.",
                "fields": ["product_id", "movement_type", "quantity", "reason", "note"],
            }
        ],
        meta=[
            ("Producto", movement.product.name),
            ("Stock actual", f"{movement.product.stock} unidades"),
            ("Registrado", movement.created_at.strftime("%d/%m/%Y %H:%M")),
        ],
    )


@bp.route("/<int:movement_id>/eliminar", methods=["POST"])
def delete(movement_id: int):
    movement = db.session.get(StockMovement, movement_id)
    if not movement:
        abort(404)

    product = movement.product
    if product.stock - movement.quantity_change < 0:
        flash("No se puede eliminar el movimiento: el stock quedaría negativo.", "danger")
    else:
        product.stock -= movement.quantity_change
        db.session.delete(movement)
        db.session.commit()
        flash("Movimiento eliminado y stock recalculado.", "info")
    return redirect(url_for("crudinventario.index"))
