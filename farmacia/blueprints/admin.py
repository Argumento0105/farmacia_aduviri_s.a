"""Panel administrativo de Farmacia Aduviri."""
from __future__ import annotations

from datetime import date, timedelta

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user
from sqlalchemy import func, or_, select

from ..extensions import db
from ..forms import CategoryForm, OrderStatusForm, ProductForm, StockAdjustForm
from ..models import Category, Order, Product, StockMovement, User
from ..services import (
    dashboard_metrics,
    inventory_alerts,
    inventory_chart,
    inventory_summary,
    recent_movements,
    recent_orders,
    status_counts,
)
from ..utils import is_safe_url, long_date_label, unique_slug

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
def require_admin():
    if not current_user.is_authenticated:
        flash("Inicia sesión con una cuenta administradora.", "warning")
        return redirect(url_for("auth.login", next=request.full_path))
    if not current_user.is_admin:
        abort(403)
    return None


def _categories():
    return list(
        db.session.scalars(select(Category).order_by(Category.sort_order, Category.name)).all()
    )


def _product_form(form: ProductForm) -> None:
    form.category_id.choices = [(category.id, category.name) for category in _categories()]


def _sku_exists(sku: str, product_id: int | None = None) -> bool:
    stmt = select(Product.id).where(Product.sku == sku)
    if product_id:
        stmt = stmt.where(Product.id != product_id)
    return db.session.scalar(stmt) is not None


def _apply_product_form(product: Product, form: ProductForm) -> None:
    form.populate_obj(product)
    product.name = form.name.data.strip()
    product.sku = form.sku.data.strip().upper()
    product.laboratory = (form.laboratory.data or "").strip() or None
    product.presentation = (form.presentation.data or "").strip() or None
    product.description = (form.description.data or "").strip() or None
    product.slug = unique_slug(Product, product.name, product.id)
    product.compare_at_price = form.compare_at_price.data or None


def _apply_category_form(category: Category, form: CategoryForm) -> None:
    category.name = form.name.data.strip()
    category.description = (form.description.data or "").strip() or None
    category.icon = form.icon.data or "pill"
    category.sort_order = form.sort_order.data if form.sort_order.data is not None else 0
    category.is_active = bool(form.is_active.data)
    category.slug = unique_slug(Category, category.name, category.id)


def _category_name_exists(name: str, category_id: int | None = None) -> bool:
    stmt = select(Category.id).where(func.lower(Category.name) == name.strip().lower())
    if category_id:
        stmt = stmt.where(Category.id != category_id)
    return db.session.scalar(stmt) is not None


def _category_summary() -> dict[str, int]:
    total = db.session.scalar(select(func.count(Category.id))) or 0
    active = (
        db.session.scalar(
            select(func.count(Category.id)).where(Category.is_active.is_(True))
        )
        or 0
    )
    products = db.session.scalar(select(func.count(Product.id))) or 0
    return {
        "total": total,
        "active": active,
        "inactive": total - active,
        "products": products,
    }


@admin_bp.route("/")
def dashboard():
    metrics = dashboard_metrics()
    return render_template(
        "admin/dashboard.html",
        metrics=metrics,
        chart=inventory_chart(),
        alerts=inventory_alerts(),
        orders=recent_orders(),
        movements=recent_movements(),
        status_counts=status_counts(),
        today_label=long_date_label(),
    )


@admin_bp.route("/productos")
def products():
    q = (request.args.get("q") or "").strip()
    category_id = request.args.get("categoria", type=int)
    status = (request.args.get("estado") or "").strip()
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except (TypeError, ValueError):
        page = 1

    stmt = select(Product)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(term),
                Product.sku.ilike(term),
                Product.laboratory.ilike(term),
            )
        )
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)
    if status == "activos":
        stmt = stmt.where(Product.is_active.is_(True))
    elif status == "inactivos":
        stmt = stmt.where(Product.is_active.is_(False))
    elif status == "bajo":
        stmt = stmt.where(Product.is_active.is_(True), Product.stock <= Product.min_stock)
    elif status == "agotados":
        stmt = stmt.where(Product.is_active.is_(True), Product.stock <= 0)

    stmt = stmt.order_by(Product.created_at.desc())
    pagination = db.paginate(stmt, page=page, per_page=12, error_out=False)
    summary = inventory_summary()

    return render_template(
        "admin/products.html",
        pagination=pagination,
        products=pagination.items,
        categories=_categories(),
        q=q,
        category_id=category_id,
        status=status,
        summary=summary,
    )


@admin_bp.route("/productos/nuevo", methods=["GET", "POST"])
def product_new():
    form = ProductForm()
    _product_form(form)
    if form.validate_on_submit():
        sku = form.sku.data.strip().upper()
        if _sku_exists(sku):
            form.sku.errors.append("Ya existe un producto con ese código.")
        else:
            product = Product()
            _apply_product_form(product, form)
            db.session.add(product)
            db.session.commit()
            flash(f"Producto «{product.name}» registrado correctamente.", "success")
            return redirect(url_for("admin.products"))

    return render_template(
        "admin/product_form.html",
        form=form,
        title="Nuevo producto",
        subtitle="Registra un nuevo artículo en el catálogo.",
        is_new=True,
    )


@admin_bp.route("/productos/<int:product_id>/editar", methods=["GET", "POST"])
def product_edit(product_id: int):
    product = db.session.get(Product, product_id)
    if not product:
        abort(404)

    form = ProductForm(obj=product)
    _product_form(form)
    if form.validate_on_submit():
        sku = form.sku.data.strip().upper()
        if _sku_exists(sku, product.id):
            form.sku.errors.append("Ya existe otro producto con ese código.")
        else:
            _apply_product_form(product, form)
            db.session.commit()
            flash(f"Producto «{product.name}» actualizado.", "success")
            return redirect(url_for("admin.products"))

    return render_template(
        "admin/product_form.html",
        form=form,
        product=product,
        title="Editar producto",
        subtitle=f"Actualiza la información de {product.name}.",
        is_new=False,
    )


@admin_bp.route("/productos/<int:product_id>/estado", methods=["POST"])
def product_toggle(product_id: int):
    product = db.session.get(Product, product_id)
    if not product:
        abort(404)
    product.is_active = not product.is_active
    db.session.commit()
    state = "activado" if product.is_active else "desactivado"
    flash(f"Producto «{product.name}» {state}.", "info")
    return redirect(request.referrer or url_for("admin.products"))


@admin_bp.route("/categorias")
def categories():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "todos").strip()

    stmt = select(Category)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(Category.name.ilike(term), Category.description.ilike(term))
        )
    if status == "activas":
        stmt = stmt.where(Category.is_active.is_(True))
    elif status == "inactivas":
        stmt = stmt.where(Category.is_active.is_(False))
    stmt = stmt.order_by(Category.sort_order, Category.name)

    return render_template(
        "admin/categories.html",
        categories=list(db.session.scalars(stmt).all()),
        summary=_category_summary(),
        q=q,
        status=status,
    )


@admin_bp.route("/categorias/nueva", methods=["GET", "POST"])
def category_new():
    form = CategoryForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        if _category_name_exists(name):
            form.name.errors.append("Ya existe una categoría con ese nombre.")
        else:
            category = Category()
            _apply_category_form(category, form)
            db.session.add(category)
            db.session.commit()
            flash(f"Categoría «{category.name}» creada correctamente.", "success")
            return redirect(url_for("admin.categories"))

    return render_template(
        "admin/category_form.html",
        form=form,
        title="Nueva categoría",
        subtitle="Crea una categoría para organizar el catálogo.",
        is_new=True,
    )


@admin_bp.route("/categorias/<int:category_id>/editar", methods=["GET", "POST"])
def category_edit(category_id: int):
    category = db.session.get(Category, category_id)
    if not category:
        abort(404)

    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        name = form.name.data.strip()
        if _category_name_exists(name, category.id):
            form.name.errors.append("Ya existe otra categoría con ese nombre.")
        else:
            _apply_category_form(category, form)
            db.session.commit()
            flash(f"Categoría «{category.name}» actualizada.", "success")
            return redirect(url_for("admin.categories"))

    return render_template(
        "admin/category_form.html",
        form=form,
        category=category,
        title="Editar categoría",
        subtitle=f"Actualiza la información de {category.name}.",
        is_new=False,
    )


@admin_bp.route("/categorias/<int:category_id>/estado", methods=["POST"])
def category_toggle(category_id: int):
    category = db.session.get(Category, category_id)
    if not category:
        abort(404)
    category.is_active = not category.is_active
    db.session.commit()
    state = "activada" if category.is_active else "desactivada"
    flash(f"Categoría «{category.name}» {state}.", "info")
    return redirect(request.referrer or url_for("admin.categories"))


@admin_bp.route("/inventario")
def inventory():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "todos").strip()
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except (TypeError, ValueError):
        page = 1

    stmt = select(Product).where(Product.is_active.is_(True))
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(Product.name.ilike(term), Product.sku.ilike(term), Product.laboratory.ilike(term))
        )
    if status == "bajo":
        stmt = stmt.where(Product.stock > 0, Product.stock <= Product.min_stock)
    elif status == "agotados":
        stmt = stmt.where(Product.stock <= 0)
    elif status == "vencer":
        stmt = stmt.where(
            Product.expiry_date.is_not(None),
            Product.expiry_date >= date.today(),
            Product.expiry_date <= date.today() + timedelta(days=30),
        )

    stmt = stmt.order_by(Product.stock.asc(), Product.name.asc())
    pagination = db.paginate(stmt, page=page, per_page=12, error_out=False)

    return render_template(
        "admin/inventory.html",
        pagination=pagination,
        products=pagination.items,
        summary=inventory_summary(),
        q=q,
        status=status,
        adjust_form=StockAdjustForm(),
    )


@admin_bp.route("/inventario/<int:product_id>/ajustar", methods=["POST"])
def inventory_adjust(product_id: int):
    product = db.session.get(Product, product_id)
    if not product:
        abort(404)

    try:
        quantity = int(request.form.get("quantity", "0"))
    except (TypeError, ValueError):
        quantity = 0
    if quantity == 0:
        flash("Indica una cantidad distinta de cero para ajustar el inventario.", "warning")
    elif product.stock + quantity < 0:
        flash("El ajuste dejaría el stock en negativo. Verifica la cantidad.", "danger")
    else:
        reason = (request.form.get("reason") or "Ajuste de inventario").strip()
        note = (request.form.get("note") or "").strip() or None
        product.stock += quantity
        db.session.add(
            StockMovement(
                product_id=product.id,
                user_id=current_user.id,
                quantity_change=quantity,
                reason=reason,
                note=note,
            )
        )
        db.session.commit()
        flash(
            f"Stock de «{product.name}» ajustado en {quantity:+d}. Nuevo stock: {product.stock}.",
            "success",
        )

    target = request.form.get("next") or request.referrer
    if is_safe_url(target):
        return redirect(target)
    return redirect(url_for("admin.inventory"))


@admin_bp.route("/pedidos")
def orders():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except (TypeError, ValueError):
        page = 1

    stmt = select(Order).join(User)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(
            or_(Order.code.ilike(term), User.full_name.ilike(term), User.email.ilike(term))
        )
    if status:
        stmt = stmt.where(Order.status == status)

    stmt = stmt.order_by(Order.created_at.desc())
    pagination = db.paginate(stmt, page=page, per_page=12, error_out=False)

    return render_template(
        "admin/orders.html",
        pagination=pagination,
        orders=pagination.items,
        q=q,
        status=status,
        counts=status_counts(),
    )


@admin_bp.route("/pedidos/<int:order_id>")
def order_detail(order_id: int):
    order = db.session.get(Order, order_id)
    if not order:
        abort(404)
    form = OrderStatusForm()
    form.status.data = order.status
    return render_template("admin/order_detail.html", order=order, form=form)


@admin_bp.route("/pedidos/<int:order_id>/estado", methods=["POST"])
def order_status(order_id: int):
    order = db.session.get(Order, order_id)
    if not order:
        abort(404)

    form = OrderStatusForm()
    if not form.validate_on_submit():
        flash("No se pudo actualizar el estado del pedido.", "danger")
        return redirect(url_for("admin.order_detail", order_id=order.id))

    new_status = form.status.data
    if order.status == "cancelado" and new_status != "cancelado":
        flash("Un pedido cancelado no puede volver a abrirse.", "warning")
    elif new_status == order.status:
        flash("El pedido ya tiene ese estado.", "info")
    else:
        if new_status == "cancelado":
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
        order.status = new_status
        db.session.commit()
        flash(f"Pedido {order.code} actualizado a «{order.status_label}».", "success")

    return redirect(url_for("admin.order_detail", order_id=order.id))


@admin_bp.route("/usuarios")
def users():
    q = (request.args.get("q") or "").strip()
    role = (request.args.get("rol") or "").strip()
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except (TypeError, ValueError):
        page = 1

    stmt = select(User)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(or_(User.full_name.ilike(term), User.email.ilike(term), User.phone.ilike(term)))
    if role in {"admin", "customer"}:
        stmt = stmt.where(User.role == role)

    stmt = stmt.order_by(User.created_at.desc())
    pagination = db.paginate(stmt, page=page, per_page=12, error_out=False)

    return render_template(
        "admin/users.html",
        pagination=pagination,
        users=pagination.items,
        q=q,
        role=role,
    )


@admin_bp.route("/usuarios/<int:user_id>/estado", methods=["POST"])
def user_toggle(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
    if user.id == current_user.id:
        flash("No puedes desactivar tu propia cuenta.", "warning")
    else:
        user.is_active = not user.is_active
        db.session.commit()
        state = "activada" if user.is_active else "desactivada"
        flash(f"Cuenta de {user.full_name} {state}.", "info")
    return redirect(request.referrer or url_for("admin.users"))
