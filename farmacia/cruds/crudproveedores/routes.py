"""CRUD de proveedores."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import or_, select

from ...extensions import db
from ...models import Product, Supplier
from ..common import admin_guard, paginate

bp = Blueprint("crudproveedores", __name__, url_prefix="/admin/proveedores")


@bp.before_request
def _guard():
    return admin_guard()


def _apply(supplier: Supplier, form) -> None:
    form.populate_obj(supplier)
    supplier.name = form.name.data.strip()
    supplier.contact_name = (form.contact_name.data or "").strip() or None
    supplier.phone = (form.phone.data or "").strip() or None
    supplier.email = (form.email.data or "").strip() or None
    supplier.address = (form.address.data or "").strip() or None
    supplier.notes = (form.notes.data or "").strip() or None


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()

    stmt = select(Supplier)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(
                Supplier.name.ilike(term),
                Supplier.contact_name.ilike(term),
                Supplier.email.ilike(term),
                Supplier.phone.ilike(term),
            )
        )
    if status == "activos":
        stmt = stmt.where(Supplier.is_active.is_(True))
    elif status == "inactivos":
        stmt = stmt.where(Supplier.is_active.is_(False))

    pagination = paginate(stmt.order_by(Supplier.name))

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": supplier.name,
                    "sub": supplier.address or "Sin dirección",
                    "icon": "truck",
                },
                {"kind": "text", "value": supplier.contact_name or "—", "muted": True},
                {"kind": "text", "value": supplier.phone or supplier.email or "—"},
                {"kind": "text", "value": f"{len(supplier.products)} productos"},
                {
                    "kind": "badge",
                    "label": "Activo" if supplier.is_active else "Inactivo",
                    "class": "success" if supplier.is_active else "neutral",
                },
            ],
            "edit_url": url_for("crudproveedores.edit", supplier_id=supplier.id),
            "delete_url": url_for("crudproveedores.delete", supplier_id=supplier.id),
            "delete_confirm": f"¿Eliminar al proveedor «{supplier.name}»?",
        }
        for supplier in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Proveedores",
        subtitle="Laboratorios y distribuidores que abastecen tu farmacia",
        icon="truck",
        columns=[
            {"label": "Proveedor"},
            {"label": "Contacto"},
            {"label": "Teléfono / correo"},
            {"label": "Productos"},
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
                    {"value": "activos", "label": "Activos"},
                    {"value": "inactivos", "label": "Inactivos"},
                ],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudproveedores.create"),
        create_label="Nuevo proveedor",
        read_label="proveedor",
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    from .forms import SupplierForm

    form = SupplierForm()
    if form.validate_on_submit():
        supplier = Supplier()
        _apply(supplier, form)
        db.session.add(supplier)
        db.session.commit()
        flash(f"Proveedor «{supplier.name}» registrado.", "success")
        return redirect(url_for("crudproveedores.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nuevo proveedor",
        subtitle="Registra un laboratorio o distribuidor.",
        icon="truck",
        is_new=True,
        back_url=url_for("crudproveedores.index"),
        sections=[
            {
                "title": "Datos del proveedor",
                "subtitle": "Información de contacto y condiciones comerciales.",
                "fields": ["name", "contact_name", "phone", "email", "address", "notes", "is_active"],
            }
        ],
    )


@bp.route("/<int:supplier_id>/editar", methods=["GET", "POST"])
def edit(supplier_id: int):
    from .forms import SupplierForm

    supplier = db.session.get(Supplier, supplier_id)
    if not supplier:
        abort(404)

    form = SupplierForm(obj=supplier)
    if form.validate_on_submit():
        _apply(supplier, form)
        db.session.commit()
        flash(f"Proveedor «{supplier.name}» actualizado.", "success")
        return redirect(url_for("crudproveedores.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar proveedor",
        subtitle=f"Actualiza los datos de {supplier.name}.",
        icon="truck",
        is_new=False,
        record=supplier,
        back_url=url_for("crudproveedores.index"),
        sections=[
            {
                "title": "Datos del proveedor",
                "subtitle": "Información de contacto y condiciones comerciales.",
                "fields": ["name", "contact_name", "phone", "email", "address", "notes", "is_active"],
            }
        ],
        meta=[
            ("Productos", str(len(supplier.products))),
            ("Registrado", supplier.created_at.strftime("%d/%m/%Y")),
        ],
    )


@bp.route("/<int:supplier_id>/eliminar", methods=["POST"])
def delete(supplier_id: int):
    supplier = db.session.get(Supplier, supplier_id)
    if not supplier:
        abort(404)

    if db.session.scalar(select(Product.id).where(Product.supplier_id == supplier.id).limit(1)):
        flash("No se puede eliminar un proveedor con productos asignados.", "warning")
    else:
        db.session.delete(supplier)
        db.session.commit()
        flash(f"Proveedor «{supplier.name}» eliminado.", "info")
    return redirect(url_for("crudproveedores.index"))
