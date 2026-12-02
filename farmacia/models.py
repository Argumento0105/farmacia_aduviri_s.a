"""Modelos de datos de la farmacia.

El esquema está pensado para ser migrado con Flask-Migrate (Alembic).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional

from flask_login import UserMixin
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


def utcnow() -> datetime:
    """Hora UTC sin zona horaria para compatibilidad con SQLite."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, onupdate=utcnow, nullable=False
    )


ORDER_STATUSES: dict[str, dict[str, str]] = {
    "pendiente": {
        "label": "Pendiente",
        "class": "warning",
        "description": "Pedido recibido, esperando confirmación.",
    },
    "preparando": {
        "label": "Preparando",
        "class": "info",
        "description": "Estamos alistando tus productos.",
    },
    "en_camino": {
        "label": "En camino",
        "class": "brand",
        "description": "Tu pedido está en ruta hacia tu domicilio.",
    },
    "entregado": {
        "label": "Entregado",
        "class": "success",
        "description": "Pedido entregado. ¡Gracias por confiar en nosotros!",
    },
    "cancelado": {
        "label": "Cancelado",
        "class": "danger",
        "description": "El pedido fue cancelado.",
    },
}


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30))
    address: Mapped[str | None] = mapped_column(String(220))
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="customer", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime)

    orders: Mapped[list["Order"]] = relationship(back_populates="user")

    # -- Seguridad ---------------------------------------------------------
    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    # -- Presentación ------------------------------------------------------
    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def first_name(self) -> str:
        return self.full_name.split(" ")[0] if self.full_name else "Cliente"

    @property
    def initials(self) -> str:
        parts = [part for part in self.full_name.split() if part]
        return "".join(part[0] for part in parts[:2]).upper() or "AD"

    @property
    def role_label(self) -> str:
        return "Administrador" if self.is_admin else "Cliente"

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User {self.email}>"


class Supplier(TimestampMixin, db.Model):
    """Laboratorio o distribuidor que abastece a la farmacia."""

    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    contact_name: Mapped[str | None] = mapped_column(String(120))
    phone: Mapped[str | None] = mapped_column(String(30))
    email: Mapped[str | None] = mapped_column(String(160))
    address: Mapped[str | None] = mapped_column(String(220))
    notes: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    products: Mapped[list["Product"]] = relationship(back_populates="supplier")

    @property
    def products_count(self) -> int:
        return len(self.products)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Supplier {self.name}>"


class Category(TimestampMixin, db.Model):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    slug: Mapped[str] = mapped_column(String(90), unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(220))
    icon: Mapped[str] = mapped_column(String(40), default="pill", nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    products: Mapped[list["Product"]] = relationship(back_populates="category")

    @property
    def active_products_count(self) -> int:
        return sum(1 for product in self.products if product.is_active)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Category {self.name}>"


class Product(TimestampMixin, db.Model):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(30), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)
    supplier_id: Mapped[int | None] = mapped_column(
        ForeignKey("suppliers.id"), index=True
    )
    image_url: Mapped[str | None] = mapped_column(String(500))
    laboratory: Mapped[str | None] = mapped_column(String(100))
    presentation: Mapped[str | None] = mapped_column(String(100))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    compare_at_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    stock: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    min_stock: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    expiry_date: Mapped[date | None] = mapped_column(Date)
    requires_prescription: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    category: Mapped["Category"] = relationship(back_populates="products", lazy="joined")
    supplier: Mapped[Optional["Supplier"]] = relationship(
        back_populates="products", lazy="joined"
    )
    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="product")
    stock_movements: Mapped[list["StockMovement"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    reviews: Mapped[list["Review"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )

    # -- Reglas de inventario ---------------------------------------------
    @property
    def is_out_of_stock(self) -> bool:
        return self.stock <= 0

    @property
    def is_low_stock(self) -> bool:
        return 0 < self.stock <= self.min_stock

    @property
    def stock_status(self) -> str:
        if self.is_out_of_stock:
            return "Agotado"
        if self.is_low_stock:
            return "Stock bajo"
        return "Disponible"

    @property
    def stock_class(self) -> str:
        if self.is_out_of_stock:
            return "danger"
        if self.is_low_stock:
            return "warning"
        return "success"

    @property
    def on_sale(self) -> bool:
        return bool(self.compare_at_price and self.compare_at_price > self.price)

    @property
    def discount_percent(self) -> int:
        if not self.on_sale:
            return 0
        return round((1 - (self.price / self.compare_at_price)) * 100)

    @property
    def category_name(self) -> str:
        return self.category.name if self.category else ""

    @property
    def supplier_name(self) -> str:
        return self.supplier.name if self.supplier else "Sin proveedor"

    @property
    def visible_reviews(self) -> list["Review"]:
        return [review for review in self.reviews if review.is_visible]

    @property
    def average_rating(self) -> float:
        reviews = self.visible_reviews
        if not reviews:
            return 0.0
        return round(sum(review.rating for review in reviews) / len(reviews), 1)

    @property
    def reviews_count(self) -> int:
        return len(self.visible_reviews)

    @property
    def expiry_label(self) -> str:
        return self.expiry_date.strftime("%d/%m/%Y") if self.expiry_date else "—"

    def is_expiring(self, days: int = 30) -> bool:
        if not self.expiry_date:
            return False
        return date.today() <= self.expiry_date <= date.today() + timedelta(days=days)

    @property
    def is_expired(self) -> bool:
        return bool(self.expiry_date and self.expiry_date < date.today())

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Product {self.sku} {self.name}>"


class Order(TimestampMixin, db.Model):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="pendiente", nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    delivery_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    payment_method: Mapped[str] = mapped_column(String(30), default="efectivo", nullable=False)
    delivery_address: Mapped[str] = mapped_column(String(240), nullable=False)
    delivery_city: Mapped[str] = mapped_column(String(80), default="El Alto", nullable=False)
    delivery_reference: Mapped[str | None] = mapped_column(String(220))
    contact_phone: Mapped[str] = mapped_column(String(30), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    prescription_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped["User"] = relationship(back_populates="orders", lazy="joined")
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan", lazy="selectin"
    )

    @property
    def status_label(self) -> str:
        return ORDER_STATUSES.get(self.status, {}).get("label", self.status.title())

    @property
    def status_class(self) -> str:
        return ORDER_STATUSES.get(self.status, {}).get("class", "info")

    @property
    def status_description(self) -> str:
        return ORDER_STATUSES.get(self.status, {}).get("description", "")

    @property
    def item_count(self) -> int:
        return sum(item.quantity for item in self.items)

    @property
    def requires_prescription(self) -> bool:
        return any(item.product and item.product.requires_prescription for item in self.items)

    @property
    def payment_label(self) -> str:
        return {
            "efectivo": "Efectivo contra entrega",
            "qr": "Transferencia QR",
            "tarjeta": "Tarjeta de débito/crédito",
        }.get(self.payment_method, self.payment_method)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Order {self.code}>"


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    product_name: Mapped[str] = mapped_column(String(160), nullable=False)
    sku: Mapped[str] = mapped_column(String(30), nullable=False)
    presentation: Mapped[str | None] = mapped_column(String(100))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    order: Mapped["Order"] = relationship(back_populates="items")
    product: Mapped[Optional["Product"]] = relationship(back_populates="order_items")

    @property
    def requires_prescription(self) -> bool:
        return bool(self.product and self.product.requires_prescription)


class StockMovement(db.Model):
    __tablename__ = "stock_movements"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    quantity_change: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(String(80), default="Ajuste", nullable=False)
    note: Mapped[str | None] = mapped_column(String(220))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, nullable=False, index=True
    )

    product: Mapped["Product"] = relationship(back_populates="stock_movements")
    user: Mapped[Optional["User"]] = relationship()

    @property
    def movement_label(self) -> str:
        return "Entrada" if self.quantity_change >= 0 else "Salida"


class Coupon(TimestampMixin, db.Model):
    """Cupón de descuento administrable desde el panel."""

    __tablename__ = "coupons"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(
        String(40), unique=True, index=True, nullable=False
    )
    description: Mapped[str | None] = mapped_column(String(220))
    discount_type: Mapped[str] = mapped_column(
        String(20), default="percent", nullable=False
    )
    value: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    min_purchase: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=Decimal("0.00"), nullable=False
    )
    valid_from: Mapped[date | None] = mapped_column(Date)
    valid_until: Mapped[date | None] = mapped_column(Date)
    max_uses: Mapped[int | None] = mapped_column(Integer)
    used_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    @property
    def discount_label(self) -> str:
        if self.discount_type == "percent":
            return f"{self.value:.0f}% de descuento"
        return f"Bs. {self.value:.2f} de descuento"

    @property
    def is_valid(self) -> bool:
        if not self.is_active:
            return False
        today = date.today()
        if self.valid_from and today < self.valid_from:
            return False
        if self.valid_until and today > self.valid_until:
            return False
        if self.max_uses is not None and self.used_count >= self.max_uses:
            return False
        return True

    @property
    def status_label(self) -> str:
        return "Vigente" if self.is_valid else "No vigente"

    @property
    def status_class(self) -> str:
        return "success" if self.is_valid else "neutral"

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Coupon {self.code}>"


class Review(TimestampMixin, db.Model):
    """Opinión de un cliente sobre un producto."""

    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"), nullable=False, index=True
    )
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    author_name: Mapped[str] = mapped_column(String(120), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    product: Mapped["Product"] = relationship(back_populates="reviews")
    user: Mapped[Optional["User"]] = relationship()

    @property
    def stars_label(self) -> str:
        return "★" * self.rating + "☆" * (5 - self.rating)

    @property
    def status_label(self) -> str:
        return "Visible" if self.is_visible else "Oculta"

    @property
    def status_class(self) -> str:
        return "success" if self.is_visible else "neutral"

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Review {self.author_name} {self.rating}/5>"


class Banner(TimestampMixin, db.Model):
    """Diapositiva del carrusel principal de la tienda."""

    __tablename__ = "banners"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    subtitle: Mapped[str | None] = mapped_column(String(240))
    image_url: Mapped[str | None] = mapped_column(String(500))
    link_url: Mapped[str | None] = mapped_column(String(300))
    cta_label: Mapped[str | None] = mapped_column(String(60))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    @property
    def status_label(self) -> str:
        return "Visible" if self.is_active else "Oculto"

    @property
    def status_class(self) -> str:
        return "success" if self.is_active else "neutral"

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Banner {self.title}>"


class Branch(TimestampMixin, db.Model):
    """Sucursal física de la farmacia."""

    __tablename__ = "branches"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    address: Mapped[str] = mapped_column(String(220), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30))
    schedule: Mapped[str | None] = mapped_column(String(140))
    manager_name: Mapped[str | None] = mapped_column(String(120))
    notes: Mapped[str | None] = mapped_column(String(220))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    @property
    def status_label(self) -> str:
        return "Abierta" if self.is_active else "Cerrada"

    @property
    def status_class(self) -> str:
        return "success" if self.is_active else "neutral"

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Branch {self.name}>"

