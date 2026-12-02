"""CRUD de cupones de descuento."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import or_, select

from ...extensions import db
from ...models import Coupon
from ...utils import date_label
from ..common import admin_guard, paginate

bp = Blueprint("crudcupones", __name__, url_prefix="/admin/cupones")


@bp.before_request
def _guard():
    return admin_guard()


def _code_exists(code: str, coupon_id: int | None = None) -> bool:
    stmt = select(Coupon.id).where(Coupon.code == code.strip().upper())
    if coupon_id:
        stmt = stmt.where(Coupon.id != coupon_id)
    return db.session.scalar(stmt) is not None


def _apply(coupon: Coupon, form) -> None:
    coupon.code = form.code.data.strip().upper()
    coupon.description = (form.description.data or "").strip() or None
    coupon.discount_type = form.discount_type.data
    coupon.value = form.value.data
    coupon.min_purchase = form.min_purchase.data or 0
    coupon.valid_from = form.valid_from.data
    coupon.valid_until = form.valid_until.data
    coupon.max_uses = form.max_uses.data
    coupon.is_active = bool(form.is_active.data)


def _validity(coupon: Coupon) -> str:
    start = date_label(coupon.valid_from) if coupon.valid_from else "Sin inicio"
    end = date_label(coupon.valid_until) if coupon.valid_until else "Sin fin"
    return f"{start} → {end}"


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()

    stmt = select(Coupon)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(or_(Coupon.code.ilike(term), Coupon.description.ilike(term)))
    if status == "vigentes":
        stmt = stmt.where(Coupon.is_active.is_(True))
    elif status == "inactivos":
        stmt = stmt.where(Coupon.is_active.is_(False))

    pagination = paginate(stmt.order_by(Coupon.created_at.desc()))

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": coupon.code,
                    "sub": coupon.description or "Sin descripción",
                    "icon": "percent",
                },
                {"kind": "text", "value": coupon.discount_label},
                {"kind": "money", "value": coupon.min_purchase},
                {"kind": "text", "value": _validity(coupon), "muted": True},
                {
                    "kind": "text",
                    "value": f"{coupon.used_count}/{coupon.max_uses}" if coupon.max_uses else f"{coupon.used_count}/∞",
                },
                {
                    "kind": "badge",
                    "label": coupon.status_label,
                    "class": coupon.status_class,
                },
            ],
            "edit_url": url_for("crudcupones.edit", coupon_id=coupon.id),
            "delete_url": url_for("crudcupones.delete", coupon_id=coupon.id),
            "delete_confirm": f"¿Eliminar el cupón «{coupon.code}»?",
        }
        for coupon in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Cupones",
        subtitle="Descuentos y promociones para tus clientes",
        icon="percent",
        columns=[
            {"label": "Cupón"},
            {"label": "Descuento"},
            {"label": "Compra mín."},
            {"label": "Vigencia"},
            {"label": "Usos"},
            {"label": "Estado"},
        ],
        rows=rows,
        filters=[
            {
                "name": "estado",
                "label": "Estado",
                "value": status,
                "options": [
                    {"value": "", "label": "Todos"},
                    {"value": "vigentes", "label": "Activos"},
                    {"value": "inactivos", "label": "Inactivos"},
                ],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudcupones.create"),
        create_label="Nuevo cupón",
        read_label="cupón",
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    from .forms import CouponForm

    form = CouponForm()
    if form.validate_on_submit():
        code = form.code.data.strip().upper()
        if _code_exists(code):
            form.code.errors.append("Ya existe un cupón con ese código.")
        elif form.valid_from.data and form.valid_until.data and form.valid_until.data < form.valid_from.data:
            form.valid_until.errors.append("La fecha final debe ser posterior al inicio.")
        else:
            coupon = Coupon()
            _apply(coupon, form)
            db.session.add(coupon)
            db.session.commit()
            flash(f"Cupón «{coupon.code}» creado.", "success")
            return redirect(url_for("crudcupones.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nuevo cupón",
        subtitle="Crea un descuento por porcentaje o monto fijo.",
        icon="percent",
        is_new=True,
        back_url=url_for("crudcupones.index"),
        sections=[
            {
                "title": "Datos del cupón",
                "subtitle": "El código se guarda en mayúsculas y debe ser único.",
                "fields": [
                    "code", "description", "discount_type", "value",
                    "min_purchase", "valid_from", "valid_until", "max_uses", "is_active",
                ],
            }
        ],
    )


@bp.route("/<int:coupon_id>/editar", methods=["GET", "POST"])
def edit(coupon_id: int):
    from .forms import CouponForm

    coupon = db.session.get(Coupon, coupon_id)
    if not coupon:
        abort(404)

    form = CouponForm(obj=coupon)
    if form.validate_on_submit():
        code = form.code.data.strip().upper()
        if _code_exists(code, coupon.id):
            form.code.errors.append("Ya existe otro cupón con ese código.")
        elif form.valid_from.data and form.valid_until.data and form.valid_until.data < form.valid_from.data:
            form.valid_until.errors.append("La fecha final debe ser posterior al inicio.")
        else:
            _apply(coupon, form)
            db.session.commit()
            flash(f"Cupón «{coupon.code}» actualizado.", "success")
            return redirect(url_for("crudcupones.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar cupón",
        subtitle=f"Actualiza el cupón {coupon.code}.",
        icon="percent",
        is_new=False,
        record=coupon,
        back_url=url_for("crudcupones.index"),
        sections=[
            {
                "title": "Datos del cupón",
                "subtitle": "El código se guarda en mayúsculas y debe ser único.",
                "fields": [
                    "code", "description", "discount_type", "value",
                    "min_purchase", "valid_from", "valid_until", "max_uses", "is_active",
                ],
            }
        ],
        meta=[
            ("Usos", f"{coupon.used_count} de {coupon.max_uses or '∞'}"),
            ("Creado", coupon.created_at.strftime("%d/%m/%Y")),
        ],
    )


@bp.route("/<int:coupon_id>/eliminar", methods=["POST"])
def delete(coupon_id: int):
    coupon = db.session.get(Coupon, coupon_id)
    if not coupon:
        abort(404)
    code = coupon.code
    db.session.delete(coupon)
    db.session.commit()
    flash(f"Cupón «{code}» eliminado.", "info")
    return redirect(url_for("crudcupones.index"))
