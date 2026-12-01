"""Consultas de negocio reutilizadas por el panel y la API."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import distinct, func, or_, select

from .extensions import db
from .models import Order, OrderItem, Product, StockMovement, User
from .utils import SPANISH_MONTHS_SHORT


def _month_start(value: date) -> date:
    return value.replace(day=1)


def _shift_month(value: date, months: int) -> date:
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    return date(year, month, 1)


def dashboard_metrics() -> dict[str, Any]:
    today = date.today()
    month_start = datetime(today.year, today.month, 1)
    soon = today + timedelta(days=30)

    products_count = db.session.scalar(
        select(func.count(Product.id)).where(Product.is_active.is_(True))
    ) or 0
    stock_total = db.session.scalar(
        select(func.coalesce(func.sum(Product.stock), 0)).where(Product.is_active.is_(True))
    ) or 0
    low_stock = db.session.scalar(
        select(func.count(Product.id)).where(
            Product.is_active.is_(True), Product.stock <= Product.min_stock
        )
    ) or 0
    expiring = db.session.scalar(
        select(func.count(Product.id)).where(
            Product.is_active.is_(True),
            Product.expiry_date.is_not(None),
            Product.expiry_date >= today,
            Product.expiry_date <= soon,
        )
    ) or 0
    orders_month = db.session.scalar(
        select(func.count(Order.id)).where(Order.created_at >= month_start)
    ) or 0
    revenue_month = db.session.scalar(
        select(func.coalesce(func.sum(Order.total), 0)).where(
            Order.created_at >= month_start, Order.status != "cancelado"
        )
    ) or Decimal("0.00")
    customers_count = db.session.scalar(
        select(func.count(User.id)).where(User.role == "customer")
    ) or 0
    pending_orders = db.session.scalar(
        select(func.count(Order.id)).where(Order.status == "pendiente")
    ) or 0

    return {
        "products_count": products_count,
        "stock_total": stock_total,
        "low_stock": low_stock,
        "expiring": expiring,
        "orders_month": orders_month,
        "revenue_month": revenue_month,
        "customers_count": customers_count,
        "pending_orders": pending_orders,
    }


def inventory_chart() -> list[dict[str, Any]]:
    """Entradas y salidas de inventario por mes (últimos 12 meses)."""
    today = date.today()
    start_month = _shift_month(today, -11)
    start_dt = datetime(start_month.year, start_month.month, 1)

    movements = db.session.scalars(
        select(StockMovement).where(StockMovement.created_at >= start_dt)
    ).all()

    buckets: dict[tuple[int, int], dict[str, int]] = {}
    for offset in range(12):
        month = _shift_month(start_month, offset)
        buckets[(month.year, month.month)] = {"in": 0, "out": 0}

    for movement in movements:
        key = (movement.created_at.year, movement.created_at.month)
        if key not in buckets:
            continue
        if movement.quantity_change >= 0:
            buckets[key]["in"] += movement.quantity_change
        else:
            buckets[key]["out"] += abs(movement.quantity_change)

    max_value = max((max(bucket["in"], bucket["out"]) for bucket in buckets.values()), default=0) or 1
    chart: list[dict[str, Any]] = []
    for offset in range(12):
        month = _shift_month(start_month, offset)
        bucket = buckets[(month.year, month.month)]
        chart.append(
            {
                "label": SPANISH_MONTHS_SHORT[month.month - 1],
                "year": month.year,
                "in": bucket["in"],
                "out": bucket["out"],
                "in_pct": max(round((bucket["in"] / max_value) * 100), 4),
                "out_pct": max(round((bucket["out"] / max_value) * 100), 4),
            }
        )
    return chart


def inventory_alerts() -> dict[str, Any]:
    today = date.today()
    soon = today + timedelta(days=30)

    low_stock_products = db.session.scalars(
        select(Product)
        .where(Product.is_active.is_(True), Product.stock <= Product.min_stock)
        .order_by(Product.stock.asc(), Product.name.asc())
        .limit(4)
    ).unique().all()

    expiring_products = db.session.scalars(
        select(Product)
        .where(
            Product.is_active.is_(True),
            Product.expiry_date.is_not(None),
            Product.expiry_date >= today,
            Product.expiry_date <= soon,
        )
        .order_by(Product.expiry_date.asc())
        .limit(4)
    ).unique().all()

    pending_rx = db.session.scalar(
        select(func.count(distinct(Order.id)))
        .select_from(Order)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .join(Product, Product.id == OrderItem.product_id)
        .where(Order.status == "pendiente", Product.requires_prescription.is_(True))
    ) or 0

    expired = db.session.scalar(
        select(func.count(Product.id)).where(
            Product.is_active.is_(True),
            Product.expiry_date.is_not(None),
            Product.expiry_date < today,
        )
    ) or 0

    return {
        "low_stock_products": low_stock_products,
        "expiring_products": expiring_products,
        "pending_rx": pending_rx,
        "expired": expired,
        "has_alerts": bool(low_stock_products or expiring_products or pending_rx or expired),
    }


def recent_orders(limit: int = 6) -> list[Order]:
    return list(
        db.session.scalars(
            select(Order).order_by(Order.created_at.desc()).limit(limit)
        ).unique().all()
    )


def recent_movements(limit: int = 6) -> list[StockMovement]:
    return list(
        db.session.scalars(
            select(StockMovement)
            .order_by(StockMovement.created_at.desc())
            .limit(limit)
        ).unique().all()
    )


def status_counts() -> dict[str, int]:
    rows = db.session.execute(
        select(Order.status, func.count(Order.id)).group_by(Order.status)
    ).all()
    counts = {status: 0 for status in ("pendiente", "preparando", "en_camino", "entregado", "cancelado")}
    for status, total in rows:
        counts[status] = total
    return counts


def inventory_summary() -> dict[str, int]:
    total = db.session.scalar(
        select(func.count(Product.id)).where(Product.is_active.is_(True))
    ) or 0
    low = db.session.scalar(
        select(func.count(Product.id)).where(
            Product.is_active.is_(True), Product.stock > 0, Product.stock <= Product.min_stock
        )
    ) or 0
    out = db.session.scalar(
        select(func.count(Product.id)).where(
            Product.is_active.is_(True), Product.stock <= 0
        )
    ) or 0
    expiring = db.session.scalar(
        select(func.count(Product.id)).where(
            Product.is_active.is_(True),
            Product.expiry_date.is_not(None),
            Product.expiry_date >= date.today(),
            Product.expiry_date <= date.today() + timedelta(days=30),
        )
    ) or 0
    return {"total": total, "low": low, "out": out, "expiring": expiring}


def admin_stats() -> dict[str, Any]:
    metrics = dashboard_metrics()
    summary = inventory_summary()
    return {
        **metrics,
        **summary,
        "status_counts": status_counts(),
    }
