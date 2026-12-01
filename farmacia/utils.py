"""Utilidades compartidas: formato, carrito y helpers de seguridad."""
from __future__ import annotations

import re
import secrets
import unicodedata
from datetime import date, datetime
from decimal import Decimal
from functools import wraps
from typing import Any, Callable, TypeVar, cast
from urllib.parse import urljoin, urlparse

from flask import abort, current_app, flash, redirect, request, session, url_for
from flask_login import current_user
from sqlalchemy import select

from .extensions import db
from .models import Category, Order, Product, utcnow

F = TypeVar("F", bound=Callable[..., Any])

SPANISH_MONTHS = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]
SPANISH_MONTHS_SHORT = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def slugify(value: str) -> str:
    """Convierte un texto en un slug URL amigable."""
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^\w\s-]", "", value.lower())
    value = re.sub(r"[\s_-]+", "-", value).strip("-")
    return value or "producto"


def unique_slug(model, base_value: str, exclude_id: int | None = None) -> str:
    """Genera un slug único para un modelo con columna slug."""
    base = slugify(base_value)
    candidate = base
    counter = 2
    while True:
        stmt = select(model.id).where(model.slug == candidate)
        if exclude_id is not None:
            stmt = stmt.where(model.id != exclude_id)
        if db.session.scalar(stmt) is None:
            return candidate
        candidate = f"{base}-{counter}"
        counter += 1


def money(value: Any) -> str:
    """Formatea un monto como moneda boliviana: Bs. 1.250,50."""
    try:
        amount = Decimal(str(value or 0)).quantize(Decimal("0.01"))
    except Exception:
        amount = Decimal("0.00")
    formatted = f"{amount:,.2f}"
    formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"Bs. {formatted}"


def date_label(value: date | datetime | None) -> str:
    if not value:
        return "—"
    return f"{value.day:02d} {SPANISH_MONTHS_SHORT[value.month - 1]} {value.year}"


def datetime_label(value: datetime | None) -> str:
    if not value:
        return "—"
    return f"{value.day:02d} {SPANISH_MONTHS_SHORT[value.month - 1]} {value.year} · {value:%H:%M}"


def long_date_label(value: date | datetime | None = None) -> str:
    value = value or datetime.now()
    return f"{value.day} de {SPANISH_MONTHS[value.month - 1]} de {value.year}"


def get_cart() -> dict[int, int]:
    """Devuelve el carrito de la sesión saneado."""
    raw = session.get("cart", {})
    if not isinstance(raw, dict):
        return {}
    cart: dict[int, int] = {}
    for key, quantity in raw.items():
        try:
            product_id = int(key)
            qty = int(quantity)
        except (TypeError, ValueError):
            continue
        if qty > 0:
            cart[product_id] = min(qty, 99)
    return cart


def save_cart(cart: dict[int, int]) -> None:
    session["cart"] = {str(product_id): qty for product_id, qty in cart.items() if qty > 0}
    session.modified = True


def cart_details() -> dict[str, Any]:
    """Arma el detalle del carrito con productos, subtotal y envío."""
    cart = get_cart()
    items: list[dict[str, Any]] = []
    subtotal = Decimal("0.00")

    if cart:
        products = db.session.scalars(
            select(Product).where(Product.id.in_(cart.keys()), Product.is_active.is_(True))
        ).unique().all()
        by_id = {product.id: product for product in products}
        for product_id, quantity in cart.items():
            product = by_id.get(product_id)
            if not product:
                continue
            qty = min(quantity, max(product.stock, 0))
            if qty <= 0:
                continue
            line_total = (product.price or Decimal("0")) * qty
            subtotal += line_total
            items.append(
                {
                    "product": product,
                    "quantity": qty,
                    "subtotal": line_total,
                }
            )

    threshold = Decimal(str(current_app.config["FREE_DELIVERY_THRESHOLD"]))
    fee = Decimal(str(current_app.config["DELIVERY_FEE"]))
    delivery_fee = Decimal("0.00") if (not items or subtotal >= threshold) else fee
    count = sum(item["quantity"] for item in items)
    missing_for_free_shipping = max(threshold - subtotal, Decimal("0.00")) if items else Decimal("0.00")

    return {
        "items": items,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "total": subtotal + delivery_fee,
        "count": count,
        "has_items": bool(items),
        "has_prescription": any(item["product"].requires_prescription for item in items),
        "free_shipping_threshold": threshold,
        "missing_for_free_shipping": missing_for_free_shipping,
        "free_shipping_progress": int(min((subtotal / threshold) * 100, 100)) if threshold else 0,
    }


def cart_count() -> int:
    return sum(get_cart().values())


def generate_order_code() -> str:
    """Código legible y único para un pedido."""
    year = datetime.now().year
    for _ in range(20):
        suffix = secrets.token_hex(2).upper()
        code = f"ADV-{year}-{suffix}"
        if db.session.scalar(select(Order.id).where(Order.code == code)) is None:
            return code
    return f"ADV-{year}-{secrets.token_hex(4).upper()}"


def get_nav_categories() -> list[Category]:
    return list(
        db.session.scalars(
            select(Category)
            .where(Category.is_active.is_(True))
            .order_by(Category.sort_order, Category.name)
        ).all()
    )


def is_safe_url(target: str | None) -> bool:
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in {"http", "https"} and ref_url.netloc == test_url.netloc


def redirect_back(default_endpoint: str = "main.index", **values: Any):
    next_url = request.form.get("next") or request.args.get("next")
    if is_safe_url(next_url):
        return redirect(cast(str, next_url))
    return redirect(url_for(default_endpoint, **values))


def admin_required(view: F) -> F:
    """Exige sesión activa y rol administrador."""

    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any):
        if not current_user.is_authenticated:
            flash("Inicia sesión para continuar.", "warning")
            return redirect(url_for("auth.login", next=request.full_path))
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return cast(F, wrapped)


def touch_login(user) -> None:
    user.last_login_at = utcnow()
    db.session.commit()
