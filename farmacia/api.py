"""API pública documentada con Flask-Ninja (OpenAPI 3.1)."""
from typing import Annotated, Any

from flask import abort, current_app
from flask_login import current_user
from flask_ninja import HttpAuthBase, NinjaAPI, Query
from flask_ninja.models import APIKey
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, or_, select

from .extensions import db
from .models import Category, Product
from .services import admin_stats
from .utils import cart_count, money


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    slug: str
    category: str
    category_slug: str
    presentation: str | None = None
    laboratory: str | None = None
    price: float
    compare_at_price: float | None = None
    stock: int
    requires_prescription: bool
    is_featured: bool
    on_sale: bool
    discount_percent: int
    stock_status: str
    image_icon: str


class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None = None
    icon: str
    product_count: int


class StatsOut(BaseModel):
    products_count: int
    stock_total: int
    low_stock: int
    expiring: int
    orders_month: int
    revenue_month: float
    revenue_month_label: str
    customers_count: int
    pending_orders: int
    status_counts: dict[str, int]


class HealthOut(BaseModel):
    status: str
    app: str
    version: str
    docs: str


class CartOut(BaseModel):
    items: int
    total: float
    total_label: str


class AdminSessionAuth(HttpAuthBase):
    """Autenticación por cookie de sesión para el panel administrativo."""

    schema_name = "adminSession"

    def __call__(self) -> Any:
        if current_user.is_authenticated and current_user.is_admin:
            return current_user
        return None

    def schema(self) -> dict:
        return {
            self.schema_name: APIKey.model_validate(
                {"type": "apiKey", "in": "cookie", "name": "session"}
            )
        }


def _product_out(product: Product) -> ProductOut:
    return ProductOut(
        id=product.id,
        sku=product.sku,
        name=product.name,
        slug=product.slug,
        category=product.category_name,
        category_slug=product.category.slug if product.category else "",
        presentation=product.presentation,
        laboratory=product.laboratory,
        price=float(product.price),
        compare_at_price=float(product.compare_at_price) if product.compare_at_price else None,
        stock=product.stock,
        requires_prescription=product.requires_prescription,
        is_featured=product.is_featured,
        on_sale=product.on_sale,
        discount_percent=product.discount_percent,
        stock_status=product.stock_status,
        image_icon=product.category.icon if product.category else "pill",
    )


def init_api(app) -> NinjaAPI:
    admin_auth = AdminSessionAuth()
    api = NinjaAPI(
        app,
        prefix="/api",
        docs_url="/docs",
        title="Aduviri Farmacia API",
        description=(
            "API pública del e-commerce de Farmacia Aduviri S.A. "
            "Permite consultar el catálogo, categorías y métricas del panel. "
            "La documentación interactiva está disponible en /api/docs."
        ),
        version="1.0.0",
    )

    @api.get(
        "/health",
        summary="Estado del servicio",
    )
    def health() -> HealthOut:
        return HealthOut(
            status="ok",
            app=current_app.config["BRAND_LEGAL_NAME"],
            version="1.0.0",
            docs="/api/docs",
        )

    @api.get(
        "/products",
        summary="Listar productos",
        description="Búsqueda por nombre, laboratorio, SKU o descripción. Solo devuelve productos activos.",
    )
    def list_products(
        q: Annotated[str, Query(description="Texto de búsqueda")] = "",
        category: Annotated[str | None, Query(description="Slug de la categoría")] = None,
        limit: Annotated[int, Query(ge=1, le=50, description="Cantidad máxima de resultados")] = 12,
    ) -> list[ProductOut]:
        stmt = select(Product).where(Product.is_active.is_(True))
        if q.strip():
            term = f"%{q.strip()}%"
            stmt = stmt.where(
                or_(
                    Product.name.ilike(term),
                    Product.description.ilike(term),
                    Product.laboratory.ilike(term),
                    Product.sku.ilike(term),
                )
            )
        if category:
            stmt = stmt.join(Category).where(Category.slug == category)
        stmt = stmt.order_by(Product.is_featured.desc(), Product.name.asc()).limit(limit)
        products = db.session.scalars(stmt).unique().all()
        return [_product_out(product) for product in products]

    @api.get(
        "/products/<int:product_id>",
        summary="Obtener un producto",
    )
    def get_product(product_id: int) -> ProductOut:
        product = db.session.get(Product, product_id)
        if not product or not product.is_active:
            abort(404, description="Producto no encontrado")
        return _product_out(product)

    @api.get(
        "/categories",
        summary="Listar categorías",
    )
    def list_categories() -> list[CategoryOut]:
        rows = db.session.execute(
            select(Category, func.count(Product.id))
            .outerjoin(
                Product,
                (Product.category_id == Category.id) & (Product.is_active.is_(True)),
            )
            .where(Category.is_active.is_(True))
            .group_by(Category.id)
            .order_by(Category.sort_order, Category.name)
        ).all()
        return [
            CategoryOut(
                id=category.id,
                name=category.name,
                slug=category.slug,
                description=category.description,
                icon=category.icon,
                product_count=count,
            )
            for category, count in rows
        ]

    @api.get(
        "/stats",
        auth=admin_auth,
        summary="Métricas del panel",
        description="Requiere una sesión activa con rol administrador (cookie de sesión).",
    )
    def stats() -> StatsOut:
        data = admin_stats()
        return StatsOut(
            products_count=data["products_count"],
            stock_total=data["stock_total"],
            low_stock=data["low_stock"],
            expiring=data["expiring"],
            orders_month=data["orders_month"],
            revenue_month=float(data["revenue_month"]),
            revenue_month_label=money(data["revenue_month"]),
            customers_count=data["customers_count"],
            pending_orders=data["pending_orders"],
            status_counts=data["status_counts"],
        )

    @api.get(
        "/cart",
        summary="Resumen del carrito de la sesión",
    )
    def cart_summary() -> CartOut:
        from .utils import cart_details

        details = cart_details()
        return CartOut(
            items=cart_count(),
            total=float(details["total"]),
            total_label=money(details["total"]),
        )

    return api
