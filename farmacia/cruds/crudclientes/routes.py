"""CRUD de clientes y usuarios del sistema."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import or_, select

from ...extensions import db
from ...models import Order, User
from ..common import admin_guard, paginate

bp = Blueprint("crudclientes", __name__, url_prefix="/admin/usuarios")


@bp.before_request
def _guard():
    return admin_guard()


def _email_exists(email: str, user_id: int | None = None) -> bool:
    stmt = select(User.id).where(User.email == email.strip().lower())
    if user_id:
        stmt = stmt.where(User.id != user_id)
    return db.session.scalar(stmt) is not None


def _apply(user: User, form, is_new: bool) -> None:
    user.full_name = form.full_name.data.strip()
    user.email = form.email.data.strip().lower()
    user.phone = (form.phone.data or "").strip() or None
    user.address = (form.address.data or "").strip() or None
    user.role = form.role.data
    user.is_active = bool(form.is_active.data)
    if form.password.data:
        user.set_password(form.password.data)


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    role = (request.args.get("rol") or "").strip()

    stmt = select(User)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(User.full_name.ilike(term), User.email.ilike(term), User.phone.ilike(term))
        )
    if role in {"admin", "customer"}:
        stmt = stmt.where(User.role == role)

    pagination = paginate(stmt.order_by(User.created_at.desc()))

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "initials": user.initials,
                    "title": user.full_name + (" (tú)" if user.id == current_user.id else ""),
                    "sub": user.email,
                },
                {"kind": "text", "value": user.phone or "—", "muted": True},
                {
                    "kind": "badge",
                    "label": user.role_label,
                    "class": "brand" if user.is_admin else "neutral",
                },
                {"kind": "text", "value": len(user.orders)},
                {"kind": "date", "value": user.created_at},
                {
                    "kind": "badge",
                    "label": "Activa" if user.is_active else "Desactivada",
                    "class": "success" if user.is_active else "danger",
                },
            ],
            "edit_url": url_for("crudclientes.edit", user_id=user.id),
            "delete_url": None if user.id == current_user.id else url_for("crudclientes.delete", user_id=user.id),
            "delete_confirm": f"¿Eliminar la cuenta de {user.full_name}?",
        }
        for user in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Clientes",
        subtitle="Cuentas registradas, roles y acceso a la tienda",
        icon="users",
        columns=[
            {"label": "Usuario"},
            {"label": "Teléfono"},
            {"label": "Rol"},
            {"label": "Pedidos"},
            {"label": "Registro"},
            {"label": "Estado"},
        ],
        rows=rows,
        filters=[
            {
                "name": "rol",
                "label": "Rol",
                "value": role,
                "options": [
                    {"value": "", "label": "Todos los roles"},
                    {"value": "customer", "label": "Clientes"},
                    {"value": "admin", "label": "Administradores"},
                ],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudclientes.create"),
        create_label="Nuevo cliente",
        read_label="cuenta",
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    from .forms import CustomerForm

    form = CustomerForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if not form.password.data:
            form.password.errors.append("Define una contraseña para la nueva cuenta.")
        elif _email_exists(email):
            form.email.errors.append("Ya existe una cuenta con ese correo.")
        else:
            user = User()
            _apply(user, form, is_new=True)
            db.session.add(user)
            db.session.commit()
            flash(f"Cuenta de {user.full_name} creada.", "success")
            return redirect(url_for("crudclientes.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nuevo cliente",
        subtitle="Crea una cuenta de cliente o administrador.",
        icon="users",
        is_new=True,
        back_url=url_for("crudclientes.index"),
        sections=[
            {
                "title": "Datos de la cuenta",
                "subtitle": "Información personal y acceso al sistema.",
                "fields": [
                    "full_name", "email", "phone", "address",
                    "role", "password", "is_active",
                ],
            }
        ],
    )


@bp.route("/<int:user_id>/editar", methods=["GET", "POST"])
def edit(user_id: int):
    from .forms import CustomerForm

    user = db.session.get(User, user_id)
    if not user:
        abort(404)

    form = CustomerForm(obj=user)
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if _email_exists(email, user.id):
            form.email.errors.append("Ya existe otra cuenta con ese correo.")
        elif user.id == current_user.id and not form.is_active.data:
            form.is_active.errors.append("No puedes desactivar tu propia cuenta.")
        elif user.id == current_user.id and form.role.data != "admin":
            form.role.errors.append("No puedes quitarte el rol de administrador.")
        else:
            _apply(user, form, is_new=False)
            db.session.commit()
            flash(f"Cuenta de {user.full_name} actualizada.", "success")
            return redirect(url_for("crudclientes.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar cuenta",
        subtitle=f"Actualiza los datos de {user.full_name}.",
        icon="users",
        is_new=False,
        record=user,
        back_url=url_for("crudclientes.index"),
        sections=[
            {
                "title": "Datos de la cuenta",
                "subtitle": "Deja la contraseña vacía para conservar la actual.",
                "fields": [
                    "full_name", "email", "phone", "address",
                    "role", "password", "is_active",
                ],
            }
        ],
        meta=[
            ("Pedidos", str(len(user.orders))),
            ("Registrado", user.created_at.strftime("%d/%m/%Y")),
            ("Último acceso", user.last_login_at.strftime("%d/%m/%Y %H:%M") if user.last_login_at else "—"),
        ],
    )


@bp.route("/<int:user_id>/eliminar", methods=["POST"])
def delete(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)

    if user.id == current_user.id:
        flash("No puedes eliminar tu propia cuenta.", "warning")
    elif user.orders or db.session.scalar(select(Order.id).where(Order.user_id == user.id).limit(1)):
        flash("No se puede eliminar una cuenta con pedidos registrados. Desactívala en su lugar.", "warning")
    else:
        name = user.full_name
        db.session.delete(user)
        db.session.commit()
        flash(f"Cuenta de {name} eliminada.", "info")
    return redirect(url_for("crudclientes.index"))
