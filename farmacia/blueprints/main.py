"""Tienda pública: catálogo, carrito y checkout."""
from __future__ import annotations

from decimal import Decimal

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import func, or_, select

from ..extensions import db
from ..forms import CheckoutForm
from ..models import Banner, Branch, Category, Order, OrderItem, Product, StockMovement
from ..utils import (
    cart_details,
    generate_order_code,
    get_cart,
    is_safe_url,
    save_cart,
)

main_bp = Blueprint("main", __name__)


def _active_products():
    return select(Product).where(Product.is_active.is_(True))


def _categories_with_counts():
    rows = db.session.execute(
        select(Category, func.count(Product.id).label("total"))
        .outerjoin(
            Product,
            (Product.category_id == Category.id) & (Product.is_active.is_(True)),
        )
        .where(Category.is_active.is_(True))
        .group_by(Category.id)
        .order_by(Category.sort_order, Category.name)
    ).all()
    return [{"category": category, "count": total} for category, total in rows]


def _redirect_after_cart(default_endpoint: str = "main.catalog"):
    target = request.form.get("next") or request.referrer
    if is_safe_url(target):
        return redirect(target)
    return redirect(url_for(default_endpoint))


@main_bp.route("/")
def index():
    featured = list(
        db.session.scalars(
            _active_products()
            .where(Product.is_featured.is_(True))
            .order_by(Product.created_at.desc())
            .limit(8)
        ).unique().all()
    )
    if len(featured) < 4:
        featured = list(
            db.session.scalars(
                _active_products().order_by(Product.created_at.desc()).limit(8)
            ).unique().all()
        )

    offers = list(
        db.session.scalars(
            _active_products()
            .where(
                Product.compare_at_price.is_not(None),
                Product.compare_at_price > Product.price,
            )
            .order_by(Product.created_at.desc())
            .limit(4)
        ).unique().all()
    )

    categories = _categories_with_counts()
    products_total = db.session.scalar(
        select(func.count(Product.id)).where(Product.is_active.is_(True))
    ) or 0
    categories_total = db.session.scalar(
        select(func.count(Category.id)).where(Category.is_active.is_(True))
    ) or 0

    banners = list(
        db.session.scalars(
            select(Banner)
            .where(Banner.is_active.is_(True))
            .order_by(Banner.sort_order, Banner.id)
        ).all()
    )

    return render_template(
        "main/index.html",
        featured=featured,
        offers=offers,
        categories=categories,
        products_total=products_total,
        categories_total=categories_total,
        banners=banners,
    )


@main_bp.route("/catalogo")
def catalog():
    q = (request.args.get("q") or "").strip()
    category_slug = (request.args.get("categoria") or "").strip()
    sort = (request.args.get("orden") or "relevancia").strip()
    on_sale = request.args.get("ofertas") == "1"
    rx_only = request.args.get("receta") == "1"
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except (TypeError, ValueError):
        page = 1

    stmt = _active_products()
    selected_category = None

    if category_slug:
        selected_category = db.session.scalar(
            select(Category).where(
                Category.slug == category_slug, Category.is_active.is_(True)
            )
        )
        if selected_category:
            stmt = stmt.where(Product.category_id == selected_category.id)
        else:
            category_slug = ""

    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(term),
                Product.description.ilike(term),
                Product.laboratory.ilike(term),
                Product.sku.ilike(term),
                Product.presentation.ilike(term),
            )
        )

    if on_sale:
        stmt = stmt.where(
            Product.compare_at_price.is_not(None),
            Product.compare_at_price > Product.price,
        )

    if rx_only:
        stmt = stmt.where(Product.requires_prescription.is_(True))

    if sort == "precio_asc":
        stmt = stmt.order_by(Product.price.asc(), Product.name.asc())
    elif sort == "precio_desc":
        stmt = stmt.order_by(Product.price.desc(), Product.name.asc())
    elif sort == "nombre":
        stmt = stmt.order_by(Product.name.asc())
    elif sort == "nuevos":
        stmt = stmt.order_by(Product.created_at.desc())
    else:
        stmt = stmt.order_by(Product.is_featured.desc(), Product.created_at.desc())

    pagination = db.paginate(
        stmt,
        page=page,
        per_page=9,
        error_out=False,
    )

    active_filters = []
    if q:
        active_filters.append({"label": f'Búsqueda: "{q}"', "remove": url_for("main.catalog", categoria=category_slug, orden=sort, ofertas="1" if on_sale else None, receta="1" if rx_only else None)})
    if selected_category:
        active_filters.append({"label": selected_category.name, "remove": url_for("main.catalog", q=q, orden=sort, ofertas="1" if on_sale else None, receta="1" if rx_only else None)})
    if on_sale:
        active_filters.append({"label": "En oferta", "remove": url_for("main.catalog", q=q, categoria=category_slug, orden=sort, receta="1" if rx_only else None)})
    if rx_only:
        active_filters.append({"label": "Requiere receta", "remove": url_for("main.catalog", q=q, categoria=category_slug, orden=sort, ofertas="1" if on_sale else None)})

    return render_template(
        "main/catalog.html",
        pagination=pagination,
        products=pagination.items,
        categories=_categories_with_counts(),
        selected_category=selected_category,
        category_slug=category_slug,
        q=q,
        sort=sort,
        on_sale=on_sale,
        rx_only=rx_only,
        active_filters=active_filters,
        total=pagination.total,
    )


@main_bp.route("/producto/<slug>")
def product_detail(slug: str):
    product = db.session.scalar(
        select(Product).where(Product.slug == slug, Product.is_active.is_(True))
    )
    if not product:
        from flask import abort

        abort(404)

    related = list(
        db.session.scalars(
            _active_products()
            .where(Product.category_id == product.category_id, Product.id != product.id)
            .order_by(Product.is_featured.desc(), Product.created_at.desc())
            .limit(4)
        ).unique().all()
    )

    return render_template("main/product.html", product=product, related=related)


@main_bp.route("/carrito")
def cart_view():
    details = cart_details()
    return render_template("main/cart.html", cart=details)


@main_bp.route("/carrito/agregar/<int:product_id>", methods=["POST"])
def cart_add(product_id: int):
    product = db.session.get(Product, product_id)
    if not product or not product.is_active:
        flash("El producto ya no está disponible.", "danger")
        return _redirect_after_cart()

    try:
        quantity = max(int(request.form.get("qty", 1)), 1)
    except (TypeError, ValueError):
        quantity = 1

    if product.stock <= 0:
        flash(f"{product.name} está agotado por el momento.", "warning")
        return _redirect_after_cart()

    cart = get_cart()
    new_quantity = cart.get(product_id, 0) + quantity
    if new_quantity > product.stock:
        new_quantity = product.stock
        flash(f"Solo quedan {product.stock} unidades de {product.name}.", "warning")
    else:
        flash(f"Agregaste {product.name} al carrito.", "success")

    cart[product_id] = new_quantity
    save_cart(cart)
    return _redirect_after_cart()


@main_bp.route("/carrito/actualizar/<int:product_id>", methods=["POST"])
def cart_update(product_id: int):
    product = db.session.get(Product, product_id)
    if not product:
        flash("Producto no encontrado.", "danger")
        return redirect(url_for("main.cart_view"))

    try:
        quantity = int(request.form.get("qty", 1))
    except (TypeError, ValueError):
        quantity = 1

    cart = get_cart()
    if quantity <= 0:
        cart.pop(product_id, None)
        flash("Producto eliminado del carrito.", "info")
    elif quantity > product.stock:
        cart[product_id] = product.stock
        flash(f"Solo hay {product.stock} unidades disponibles.", "warning")
    else:
        cart[product_id] = quantity
        flash("Cantidad actualizada.", "success")
    save_cart(cart)
    return redirect(url_for("main.cart_view"))


@main_bp.route("/carrito/eliminar/<int:product_id>", methods=["POST"])
def cart_remove(product_id: int):
    cart = get_cart()
    cart.pop(product_id, None)
    save_cart(cart)
    flash("Producto eliminado del carrito.", "info")
    return redirect(url_for("main.cart_view"))


@main_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    details = cart_details()
    if not details["has_items"]:
        flash("Tu carrito está vacío. Agrega productos para continuar.", "warning")
        return redirect(url_for("main.catalog"))

    form = CheckoutForm()
    if request.method == "GET":
        form.full_name.data = current_user.full_name
        form.contact_phone.data = current_user.phone or ""
        form.delivery_address.data = current_user.address or ""
        form.delivery_city.data = "El Alto"

    if form.validate_on_submit():
        if details["has_prescription"] and not form.prescription_confirmed.data:
            form.prescription_confirmed.errors = [
                "Debes confirmar que presentarás la receta médica al recibir el pedido."
            ]
            flash("Confirma la presentación de la receta para continuar.", "warning")
        else:
            # Verificación final de stock antes de confirmar.
            for item in details["items"]:
                if item["quantity"] > item["product"].stock:
                    flash(
                        f"Stock insuficiente de {item['product'].name}. Actualiza tu carrito.",
                        "danger",
                    )
                    return redirect(url_for("main.cart_view"))

            order = Order(
                code=generate_order_code(),
                user_id=current_user.id,
                status="pendiente",
                subtotal=details["subtotal"],
                delivery_fee=details["delivery_fee"],
                total=details["total"],
                payment_method=form.payment_method.data,
                delivery_address=form.delivery_address.data.strip(),
                delivery_city=form.delivery_city.data,
                delivery_reference=(form.delivery_reference.data or "").strip() or None,
                contact_phone=form.contact_phone.data.strip(),
                notes=(form.notes.data or "").strip() or None,
                prescription_confirmed=bool(form.prescription_confirmed.data),
            )
            db.session.add(order)
            db.session.flush()

            for item in details["items"]:
                product = item["product"]
                quantity = item["quantity"]
                db.session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        product_name=product.name,
                        sku=product.sku,
                        presentation=product.presentation,
                        unit_price=product.price,
                        quantity=quantity,
                        subtotal=item["subtotal"],
                    )
                )
                product.stock -= quantity
                db.session.add(
                    StockMovement(
                        product_id=product.id,
                        user_id=current_user.id,
                        quantity_change=-quantity,
                        reason="Venta",
                        note=f"Pedido {order.code}",
                    )
                )

            db.session.commit()
            save_cart({})
            flash(
                f"¡Pedido {order.code} confirmado! Te contactaremos para coordinar la entrega.",
                "success",
            )
            return redirect(url_for("account.order_detail", code=order.code))

    return render_template(
        "main/checkout.html",
        form=form,
        cart=details,
    )


@main_bp.route("/ofertas")
def offers():
    return redirect(url_for("main.catalog", ofertas=1))


@main_bp.route("/nosotros")
def about():
    branches = list(
        db.session.scalars(
            select(Branch)
            .where(Branch.is_active.is_(True))
            .order_by(Branch.sort_order, Branch.name)
        ).all()
    )
    return render_template("main/about.html", branches=branches)
