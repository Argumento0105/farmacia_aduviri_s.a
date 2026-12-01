"""Área privada del cliente."""
from __future__ import annotations

from decimal import Decimal

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func, select

from ..extensions import db
from ..forms import ProfileForm
from ..models import Order, User
from ..utils import long_date_label

account_bp = Blueprint("account", __name__, url_prefix="/cuenta")


@account_bp.before_request
@login_required
def require_login():
    return None


@account_bp.route("/")
def index():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        existing = db.session.scalar(
            select(User).where(func.lower(User.email) == email, User.id != current_user.id)
        )
        if existing:
            form.email.errors.append("Ese correo ya está registrado por otra cuenta.")
        else:
            current_user.full_name = form.full_name.data.strip()
            current_user.email = email
            current_user.phone = (form.phone.data or "").strip() or None
            current_user.address = (form.address.data or "").strip() or None
            db.session.commit()
            flash("Tus datos se actualizaron correctamente.", "success")
            return redirect(url_for("account.index"))

    orders = list(
        db.session.scalars(
            select(Order)
            .where(Order.user_id == current_user.id)
            .order_by(Order.created_at.desc())
        ).unique().all()
    )
    total_spent = sum(
        (order.total for order in orders if order.status != "cancelado"),
        Decimal("0.00"),
    )
    delivered = sum(1 for order in orders if order.status == "entregado")

    return render_template(
        "account/index.html",
        form=form,
        orders=orders[:4],
        orders_total=len(orders),
        total_spent=total_spent,
        delivered=delivered,
        member_since=long_date_label(current_user.created_at),
    )


@account_bp.route("/pedidos")
def orders():
    items = list(
        db.session.scalars(
            select(Order)
            .where(Order.user_id == current_user.id)
            .order_by(Order.created_at.desc())
        ).unique().all()
    )
    return render_template("account/orders.html", orders=items)


@account_bp.route("/pedidos/<code>")
def order_detail(code: str):
    order = db.session.scalar(
        select(Order).where(Order.code == code, Order.user_id == current_user.id)
    )
    if not order:
        abort(404)

    flow = ["pendiente", "preparando", "en_camino", "entregado"]
    current_index = flow.index(order.status) if order.status in flow else -1
    steps = []
    for index, key in enumerate(flow):
        steps.append(
            {
                "key": key,
                "label": {
                    "pendiente": "Recibido",
                    "preparando": "Preparando",
                    "en_camino": "En camino",
                    "entregado": "Entregado",
                }[key],
                "done": index <= current_index,
                "active": index == current_index,
            }
        )

    return render_template("account/order_detail.html", order=order, steps=steps)
