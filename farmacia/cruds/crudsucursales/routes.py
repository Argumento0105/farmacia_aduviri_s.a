"""CRUD de sucursales."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import or_, select

from ...extensions import db
from ...models import Branch
from ..common import admin_guard, paginate

bp = Blueprint("crudsucursales", __name__, url_prefix="/admin/sucursales")


@bp.before_request
def _guard():
    return admin_guard()


def _apply(branch: Branch, form) -> None:
    branch.name = form.name.data.strip()
    branch.address = form.address.data.strip()
    branch.phone = (form.phone.data or "").strip() or None
    branch.schedule = (form.schedule.data or "").strip() or None
    branch.manager_name = (form.manager_name.data or "").strip() or None
    branch.notes = (form.notes.data or "").strip() or None
    branch.sort_order = form.sort_order.data if form.sort_order.data is not None else 0
    branch.is_active = bool(form.is_active.data)


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()

    stmt = select(Branch)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(Branch.name.ilike(term), Branch.address.ilike(term), Branch.manager_name.ilike(term))
        )
    if status == "activas":
        stmt = stmt.where(Branch.is_active.is_(True))
    elif status == "inactivas":
        stmt = stmt.where(Branch.is_active.is_(False))

    pagination = paginate(stmt.order_by(Branch.sort_order, Branch.name), per_page=20)

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": branch.name,
                    "sub": branch.notes or "Sucursal Aduviri",
                    "icon": "map-pin",
                },
                {"kind": "text", "value": branch.address},
                {"kind": "text", "value": branch.phone or "—", "muted": True},
                {"kind": "text", "value": branch.schedule or "—", "muted": True},
                {"kind": "text", "value": branch.sort_order},
                {
                    "kind": "badge",
                    "label": branch.status_label,
                    "class": branch.status_class,
                },
            ],
            "edit_url": url_for("crudsucursales.edit", branch_id=branch.id),
            "delete_url": url_for("crudsucursales.delete", branch_id=branch.id),
            "delete_confirm": f"¿Eliminar la sucursal «{branch.name}»?",
        }
        for branch in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Sucursales",
        subtitle="Puntos de atención y horarios de la farmacia",
        icon="map-pin",
        columns=[
            {"label": "Sucursal"},
            {"label": "Dirección"},
            {"label": "Teléfono"},
            {"label": "Horario"},
            {"label": "Orden"},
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
                    {"value": "activas", "label": "Abiertas"},
                    {"value": "inactivas", "label": "Cerradas"},
                ],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudsucursales.create"),
        create_label="Nueva sucursal",
        read_label="sucursal",
    )


@bp.route("/nueva", methods=["GET", "POST"])
def create():
    from .forms import BranchForm

    form = BranchForm()
    if form.validate_on_submit():
        branch = Branch()
        _apply(branch, form)
        db.session.add(branch)
        db.session.commit()
        flash(f"Sucursal «{branch.name}» creada.", "success")
        return redirect(url_for("crudsucursales.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nueva sucursal",
        subtitle="Registra un punto de atención de la farmacia.",
        icon="map-pin",
        is_new=True,
        back_url=url_for("crudsucursales.index"),
        sections=[
            {
                "title": "Datos de la sucursal",
                "subtitle": "Dirección, horario y responsable.",
                "fields": [
                    "name", "address", "phone", "schedule",
                    "manager_name", "notes", "sort_order", "is_active",
                ],
            }
        ],
    )


@bp.route("/<int:branch_id>/editar", methods=["GET", "POST"])
def edit(branch_id: int):
    from .forms import BranchForm

    branch = db.session.get(Branch, branch_id)
    if not branch:
        abort(404)

    form = BranchForm(obj=branch)
    if form.validate_on_submit():
        _apply(branch, form)
        db.session.commit()
        flash(f"Sucursal «{branch.name}» actualizada.", "success")
        return redirect(url_for("crudsucursales.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar sucursal",
        subtitle=f"Actualiza los datos de {branch.name}.",
        icon="map-pin",
        is_new=False,
        record=branch,
        back_url=url_for("crudsucursales.index"),
        sections=[
            {
                "title": "Datos de la sucursal",
                "subtitle": "Dirección, horario y responsable.",
                "fields": [
                    "name", "address", "phone", "schedule",
                    "manager_name", "notes", "sort_order", "is_active",
                ],
            }
        ],
        meta=[
            ("Registrada", branch.created_at.strftime("%d/%m/%Y")),
        ],
    )


@bp.route("/<int:branch_id>/eliminar", methods=["POST"])
def delete(branch_id: int):
    branch = db.session.get(Branch, branch_id)
    if not branch:
        abort(404)
    name = branch.name
    db.session.delete(branch)
    db.session.commit()
    flash(f"Sucursal «{name}» eliminada.", "info")
    return redirect(url_for("crudsucursales.index"))
