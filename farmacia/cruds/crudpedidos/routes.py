"""CRUD de pedidos."""
from __future__ import annotations

from decimal import Decimal

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user
from sqlalchemy import or_, select

from ...extensions import db
from ...models import (
    ORDER_STATUSES,
    Order,
    OrderItem,
    Product,
    StockMovement,
    User,
)
from ...utils import generate_order_code
from ..common import admin_guard, paginate

bp = Blueprint(
    "crudpedidos",
    __name__,
    url_prefix="/admin/pedidos",
    template_folder="templates",
)


@bp.before_request
def _guard():
    return admin_guard()


def _customers() -> list[User]:
    return list(db.session.scalars(select(User).order_by(User.full_name)).all())


def _products() -> list[Product]:
    return list(
        db.session.scalars(select(Product).order_by(Product.name)).unique().all()
    )


def _configure(form) -> None:
    form.user_id.choices = [(user.id, f"{user.full_name} · {user.email}") for user in _customers()]


def _parse_items() -> dict[int, int]:
    product_ids = request.form.getlist("product_id")
    quantities = request.form.getlist("quantity")
    items: dict[int, int] = {}
    for raw_id, raw_qty in zip(product_ids, quantities):
        try:
            product_id = int(raw_id)
            quantity = int(raw_qty)
        except (TypeError, ValueError):
            continue
        if product_id <= 0 or quantity <= 0:
            continue
        items[product_id] = min(items.get(product_id, 0) + quantity, 999)
    return items


def _totals(subtotal: Decimal) -> tuple[Decimal, Decimal]:
    threshold = Decimal(str(current_app.config["FREE_DELIVERY_THRESHOLD"]))
    fee = Decimal(str(current_app.config["DELIVERY_FEE"]))
    delivery = Decimal("0.00") if subtotal >= threshold else fee
    return delivery, subtotal + delivery


def _build_items(order: Order, items: dict[int, int], products: dict[int, Product]) -> Decimal:
    subtotal = Decimal("0.00")
    order.items = []
    for product_id, quantity in items.items():
        product = products[product_id]
        line_total = product.price * quantity
        subtotal += line_total
        order.items.append(
            OrderItem(
                product_id=product.id,
                product_name=product.name,
                sku=product.sku,
                presentation=product.presentation,
                unit_price=product.price,
                quantity=quantity,
                subtotal=line_total,
            )
        )
    return subtotal


def _form_items(order: Order | None = None) -> list[dict]:
    if not order:
        return [{"product_id": 0, "quantity": 1}]
    return [
        {
            "product_id": item.product_id or 0,
            "quantity": item.quantity,
            "name": item.product_name,
            "price": item.unit_price,
            "subtotal": item.subtotal,
        }
        for item in order.items
    ]


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()

    stmt = select(Order).join(User)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(Order.code.ilike(term), User.full_name.ilike(term), User.email.ilike(term))
        )
    if status:
        stmt = stmt.where(Order.status == status)

    pagination = paginate(stmt.order_by(Order.created_at.desc()))

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": order.code,
                    "sub": order.payment_label,
                    "icon": "clipboard",
                },
                {
                    "kind": "media",
                    "initials": order.user.initials,
                    "title": order.user.full_name,
                    "sub": order.user.email,
                },
                {"kind": "date", "value": order.created_at},
                {"kind": "text", "value": f"{order.item_count} productos"},
                {"kind": "money", "value": order.total},
                {
                    "kind": "badge",
                    "label": order.status_label,
                    "class": order.status_class,
                },
            ],
            "detail_url": url_for("crudpedidos.detail", order_id=order.id),
            "edit_url": url_for("crudpedidos.edit", order_id=order.id),
            "delete_url": url_for("crudpedidos.delete", order_id=order.id),
            "delete_confirm": f"¿Eliminar el pedido {order.code}? Se devolverá el stock si no está cancelado.",
        }
        for order in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Pedidos",
        subtitle="Gestiona, edita y da seguimiento a las compras de tus clientes",
        icon="clipboard",
        columns=[
            {"label": "Pedido"},
            {"label": "Cliente"},
            {"label": "Fecha"},
            {"label": "Productos"},
            {"label": "Total"},
            {"label": "Estado"},
        ],
        rows=rows,
        filters=[
            {
                "name": "estado",
                "label": "Estado",
                "value": status,
                "options": [{"value": "", "label": "Todos los estados"}]
                + [{"value": key, "label": meta["label"]} for key, meta in ORDER_STATUSES.items()],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudpedidos.create"),
        create_label="Nuevo pedido",
        read_label="pedido",
    )


@bp.route("/<int:order_id>")
def detail(order_id: int):
    order = db.session.get(Order, order_id)
    if not order:
        abort(404)
    return render_template("crudpedidos/order_detail.html", order=order)


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    from .forms import OrderAdminForm

    form = OrderAdminForm()
    _configure(form)
    products = {product.id: product for product in _products()}

    if form.validate_on_submit():
        items = {
            product_id: quantity
            for product_id, quantity in _parse_items().items()
            if product_id in products
        }
        if not items:
            flash("Agrega al menos un producto al pedido.", "warning")
        else:
            order = Order(
                code=generate_order_code(),
                user_id=form.user_id.data,
                status=form.status.data,
                subtotal=Decimal("0.00"),
                delivery_fee=Decimal("0.00"),
                total=Decimal("0.00"),
                payment_method=form.payment_method.data,
                delivery_address=form.delivery_address.data.strip(),
                delivery_city=form.delivery_city.data,
                delivery_reference=(form.delivery_reference.data or "").strip() or None,
                contact_phone=form.contact_phone.data.strip(),
                notes=(form.notes.data or "").strip() or None,
                prescription_confirmed=bool(form.prescription_confirmed.data),
            )
            subtotal = _build_items(order, items, products)
            delivery, total = _totals(subtotal)
            order.subtotal = subtotal
            order.delivery_fee = delivery
            order.total = total
            db.session.add(order)

            if order.status != "cancelado":
                for product_id, quantity in items.items():
                    product = products[product_id]
                    product.stock -= quantity
                    db.session.add(
                        StockMovement(
                            product_id=product.id,
                            user_id=current_user.id,
                            quantity_change=-quantity,
                            reason="Venta",
                            note=f"Pedido {order.code} (manual)",
                        )
                    )
            db.session.commit()
            flash(f"Pedido {order.code} creado correctamente.", "success")
            return redirect(url_for("crudpedidos.detail", order_id=order.id))

    return render_template(
        "crudpedidos/order_form.html",
        form=form,
        products=_products(),
        items=_form_items(),
        title="Nuevo pedido",
        subtitle="Registra un pedido manual para un cliente.",
        is_new=True,
        fee=current_app.config["DELIVERY_FEE"],
        threshold=current_app.config["FREE_DELIVERY_THRESHOLD"],
    )


@bp.route("/<int:order_id>/editar", methods=["GET", "POST"])
def edit(order_id: int):
    from .forms import OrderAdminForm

    order = db.session.get(Order, order_id)
    if not order:
        abort(404)
    if order.status == "cancelado":
        flash("Un pedido cancelado no se puede editar. Puedes eliminarlo si lo necesitas.", "warning")
        return redirect(url_for("crudpedidos.detail", order_id=order.id))

    form = OrderAdminForm(obj=order)
    _configure(form)
    products = {product.id: product for product in _products()}
    old_items = {
        item.product_id: item.quantity for item in order.items if item.product_id is not None
    }

    if form.validate_on_submit():
        new_items = {
            product_id: quantity
            for product_id, quantity in _parse_items().items()
            if product_id in products
        }
        if not new_items:
            flash("El pedido debe tener al menos un producto.", "warning")
        else:
            if form.status.data == "cancelado":
                for item in order.items:
                    if item.product:
                        item.product.stock += item.quantity
                        db.session.add(
                            StockMovement(
                                product_id=item.product.id,
                                user_id=current_user.id,
                                quantity_change=item.quantity,
                                reason="Cancelación",
                                note=f"Pedido {order.code} cancelado",
                            )
                        )
                order.status = "cancelado"
            else:
                insufficient = []
                for product_id, quantity in new_items.items():
                    product = products[product_id]
                    available = product.stock + old_items.get(product_id, 0)
                    if quantity > available:
                        insufficient.append(product.name)
                if insufficient:
                    flash(
                        "Stock insuficiente para: " + ", ".join(insufficient) + ".",
                        "danger",
                    )
                    return render_template(
                        "crudpedidos/order_form.html",
                        form=form,
                        products=_products(),
                        items=_form_items(order),
                        title="Editar pedido",
                        subtitle=f"Pedido {order.code}",
                        is_new=False,
                        order=order,
                        fee=current_app.config["DELIVERY_FEE"],
                        threshold=current_app.config["FREE_DELIVERY_THRESHOLD"],
                    )

                for product_id in set(old_items) | set(new_items):
                    delta = new_items.get(product_id, 0) - old_items.get(product_id, 0)
                    if not delta:
                        continue
                    product = products[product_id]
                    product.stock -= delta
                    db.session.add(
                        StockMovement(
                            product_id=product.id,
                            user_id=current_user.id,
                            quantity_change=-delta,
                            reason="Venta",
                            note=f"Ajuste de pedido {order.code}",
                        )
                    )
                subtotal = _build_items(order, new_items, products)
                delivery, total = _totals(subtotal)
                order.subtotal = subtotal
                order.delivery_fee = delivery
                order.total = total
                order.status = form.status.data

            order.user_id = form.user_id.data
            order.payment_method = form.payment_method.data
            order.delivery_address = form.delivery_address.data.strip()
            order.delivery_city = form.delivery_city.data
            order.delivery_reference = (form.delivery_reference.data or "").strip() or None
            order.contact_phone = form.contact_phone.data.strip()
            order.notes = (form.notes.data or "").strip() or None
            order.prescription_confirmed = bool(form.prescription_confirmed.data)
            db.session.commit()
            flash(f"Pedido {order.code} actualizado.", "success")
            return redirect(url_for("crudpedidos.detail", order_id=order.id))

    return render_template(
        "crudpedidos/order_form.html",
        form=form,
        products=_products(),
        items=_form_items(order),
        title="Editar pedido",
        subtitle=f"Pedido {order.code} · {order.user.full_name}",
        is_new=False,
        order=order,
        fee=current_app.config["DELIVERY_FEE"],
        threshold=current_app.config["FREE_DELIVERY_THRESHOLD"],
    )


@bp.route("/<int:order_id>/eliminar", methods=["POST"])
def delete(order_id: int):
    order = db.session.get(Order, order_id)
    if not order:
        abort(404)

    if order.status != "cancelado":
        for item in order.items:
            if item.product:
                item.product.stock += item.quantity
                db.session.add(
                    StockMovement(
                        product_id=item.product.id,
                        user_id=current_user.id,
                        quantity_change=item.quantity,
                        reason="Cancelación",
                        note=f"Pedido {order.code} eliminado",
                    )
                )

    code = order.code
    db.session.delete(order)
    db.session.commit()
    flash(f"Pedido {code} eliminado y stock restaurado.", "info")
    return redirect(url_for("crudpedidos.index"))
