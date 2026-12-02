"""Pruebas de integración de la tienda Aduviri.

Se ejecutan con una base de datos SQLite en memoria, de modo que no tocan los
datos de demostración de ``instance/farmacia.db``.

Uso:
    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import unittest
from decimal import Decimal

from farmacia import create_app
from farmacia.extensions import db
from farmacia.models import (
    Banner,
    Branch,
    Category,
    Coupon,
    Order,
    Product,
    Review,
    Supplier,
    User,
)


class AduviriTestCase(unittest.TestCase):
    """Base con app aislada, datos mínimos y utilidades de sesión."""

    def setUp(self) -> None:
        self.app = create_app(
            {
                "TESTING": True,
                "WTF_CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
            }
        )
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self._seed()
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def _seed(self) -> None:
        category = Category(
            name="Medicamentos",
            slug="medicamentos",
            icon="pill",
            sort_order=0,
            is_active=True,
        )
        db.session.add(category)
        db.session.flush()

        product = Product(
            sku="MED-001",
            name="Paracetamol 500 mg",
            slug="paracetamol-500-mg",
            description="Analgésico de prueba.",
            category_id=category.id,
            laboratory="Bagó",
            presentation="Caja x 20 tabletas",
            price=Decimal("8.50"),
            stock=100,
            min_stock=10,
            is_active=True,
            is_featured=True,
        )
        db.session.add(product)

        admin = User(
            full_name="Administrador Prueba",
            email="admin@test.com",
            role="admin",
            is_active=True,
        )
        admin.set_password("Admin123!")

        customer = User(
            full_name="Cliente Prueba",
            email="cliente@test.com",
            role="customer",
            is_active=True,
        )
        customer.set_password("Demo123!")

        db.session.add_all([admin, customer])
        db.session.commit()

        self.product_id = product.id
        self.product_slug = product.slug

    # -- Utilidades --------------------------------------------------------
    def login(self, email: str, password: str):
        return self.client.post(
            "/login", data={"email": email, "password": password}
        )

    def login_customer(self):
        return self.login("cliente@test.com", "Demo123!")

    def login_admin(self):
        return self.login("admin@test.com", "Admin123!")

    # -- Tienda ------------------------------------------------------------
    def test_public_pages_render(self) -> None:
        for path in (
            "/",
            "/catalogo",
            f"/producto/{self.product_slug}",
            "/carrito",
            "/nosotros",
            "/login",
            "/registro",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_unknown_page_returns_404(self) -> None:
        response = self.client.get("/ruta-que-no-existe")
        self.assertEqual(response.status_code, 404)

    # -- Autenticación -----------------------------------------------------
    def test_customer_login_and_account(self) -> None:
        response = self.login_customer()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/cuenta/").status_code, 200)
        self.assertEqual(self.client.get("/cuenta/pedidos").status_code, 200)

    def test_invalid_login_is_rejected(self) -> None:
        response = self.login("cliente@test.com", "clave-incorrecta")
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(self.client.get("/cuenta/").status_code, 200)

    # -- Carrito y checkout ------------------------------------------------
    def test_cart_and_checkout_flow(self) -> None:
        self.login_customer()

        added = self.client.post(
            f"/carrito/agregar/{self.product_id}", data={"qty": "2"}
        )
        self.assertEqual(added.status_code, 302)

        cart = self.client.get("/carrito")
        self.assertEqual(cart.status_code, 200)
        self.assertIn("Paracetamol 500 mg", cart.get_data(as_text=True))

        checkout = self.client.post(
            "/checkout",
            data={
                "full_name": "Cliente Prueba",
                "contact_phone": "71234567",
                "delivery_address": "Av. 6 de Marzo 1450",
                "delivery_city": "El Alto",
                "delivery_reference": "Portón verde",
                "payment_method": "efectivo",
                "notes": "Llamar al llegar",
            },
        )
        self.assertEqual(checkout.status_code, 302)
        self.assertIn("/cuenta/pedidos/", checkout.headers["Location"])

        order = db.session.query(Order).one()
        self.assertEqual(order.status, "pendiente")
        self.assertEqual(order.items[0].quantity, 2)
        self.assertEqual(order.subtotal, Decimal("17.00"))
        self.assertEqual(order.delivery_fee, Decimal("10.00"))
        self.assertEqual(order.total, Decimal("27.00"))

        product = db.session.get(Product, self.product_id)
        self.assertEqual(product.stock, 98)

        empty_cart = self.client.get("/carrito")
        self.assertIn("Tu carrito está vacío", empty_cart.get_data(as_text=True))

    # -- Control de acceso -------------------------------------------------
    def test_admin_panel_requires_admin_role(self) -> None:
        anonymous = self.client.get("/admin/")
        self.assertEqual(anonymous.status_code, 302)

        self.login_customer()
        self.assertEqual(self.client.get("/admin/").status_code, 403)

        self.client.post("/logout", data={})
        self.login_admin()
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_admin_cannot_deactivate_self(self) -> None:
        self.login_admin()
        admin = db.session.query(User).filter_by(email="admin@test.com").one()
        response = self.client.post(
            f"/admin/usuarios/{admin.id}/editar",
            data={
                "full_name": admin.full_name,
                "email": admin.email,
                "phone": "",
                "address": "",
                "role": "admin",
                "password": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("No puedes desactivar tu propia cuenta", response.get_data(as_text=True))
        self.assertTrue(db.session.get(User, admin.id).is_active)

    # -- Categorías --------------------------------------------------------
    def test_admin_can_create_category(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/categorias/nueva",
            data={
                "name": "Cuidado capilar",
                "description": "Shampoos y tratamientos para el cabello.",
                "icon": "heart",
                "sort_order": "3",
                "is_active": "y",
            },
        )
        self.assertEqual(response.status_code, 302)

        category = (
            db.session.query(Category).filter_by(name="Cuidado capilar").one()
        )
        self.assertEqual(category.slug, "cuidado-capilar")
        self.assertEqual(category.icon, "heart")
        self.assertEqual(category.sort_order, 3)
        self.assertTrue(category.is_active)

        home = self.client.get("/")
        self.assertIn("Cuidado capilar", home.get_data(as_text=True))

    def test_category_name_must_be_unique(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/categorias/nueva",
            data={
                "name": "medicamentos",
                "description": "Duplicada.",
                "icon": "pill",
                "sort_order": "0",
                "is_active": "y",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            db.session.query(Category).filter_by(name="medicamentos").count(), 0
        )

    # -- CRUD administrativos ---------------------------------------------
    def test_all_admin_crud_pages_render(self) -> None:
        self.login_admin()
        urls = (
            "/admin/",
            "/admin/productos/",
            "/admin/categorias/",
            "/admin/proveedores/",
            "/admin/inventario/",
            "/admin/pedidos/",
            "/admin/usuarios/",
            "/admin/cupones/",
            "/admin/resenas/",
            "/admin/carrusel/",
            "/admin/sucursales/",
        )
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200, msg=url)

        forms = (
            "/admin/productos/nuevo",
            "/admin/categorias/nueva",
            "/admin/proveedores/nuevo",
            "/admin/inventario/nuevo",
            "/admin/pedidos/nuevo",
            "/admin/usuarios/nuevo",
            "/admin/cupones/nuevo",
            "/admin/resenas/nueva",
            "/admin/carrusel/nuevo",
            "/admin/sucursales/nueva",
        )
        for url in forms:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200, msg=url)

    def test_admin_can_create_product_with_image_url(self) -> None:
        self.login_admin()
        category = db.session.query(Category).filter_by(slug="medicamentos").one()
        response = self.client.post(
            "/admin/productos/nuevo",
            data={
                "name": "Ibuprofeno 600 mg",
                "sku": "MED-600",
                "category_id": str(category.id),
                "supplier_id": "0",
                "image_url": "https://placehold.co/600x600/e8f3ee/0b5a4d?text=Ibuprofeno",
                "laboratory": "Bagó",
                "presentation": "Caja x 20 tabletas",
                "description": "Antiinflamatorio de prueba.",
                "price": "15.50",
                "compare_at_price": "18.00",
                "stock": "30",
                "min_stock": "10",
                "expiry_date": "2030-12-31",
                "is_active": "y",
            },
        )
        self.assertEqual(response.status_code, 302)

        product = db.session.query(Product).filter_by(sku="MED-600").one()
        self.assertEqual(product.image_url, "https://placehold.co/600x600/e8f3ee/0b5a4d?text=Ibuprofeno")
        self.assertIsNone(product.supplier_id)
        self.assertEqual(product.stock, 30)

    def test_admin_can_create_supplier(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/proveedores/nuevo",
            data={
                "name": "Laboratorio Prueba",
                "contact_name": "Lic. Prueba",
                "phone": "70000000",
                "email": "proveedor@test.com",
                "address": "El Alto",
                "notes": "Proveedor de prueba.",
                "is_active": "y",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            db.session.query(Supplier).filter_by(name="Laboratorio Prueba").count(), 1
        )

    def test_admin_can_create_coupon(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/cupones/nuevo",
            data={
                "code": "TEST10",
                "description": "Cupón de prueba",
                "discount_type": "percent",
                "value": "10.00",
                "min_purchase": "50.00",
                "valid_from": "2026-01-01",
                "valid_until": "2026-12-31",
                "max_uses": "100",
                "is_active": "y",
            },
        )
        self.assertEqual(response.status_code, 302)
        coupon = db.session.query(Coupon).filter_by(code="TEST10").one()
        self.assertEqual(coupon.discount_label, "10% de descuento")

    def test_admin_can_create_branch_and_banner(self) -> None:
        self.login_admin()
        branch = self.client.post(
            "/admin/sucursales/nueva",
            data={
                "name": "Sucursal Prueba",
                "address": "Av. Prueba 123, El Alto",
                "phone": "70000001",
                "schedule": "Lun. a Dom. · 08:00 a 20:00",
                "manager_name": "Lic. Prueba",
                "notes": "",
                "sort_order": "1",
                "is_active": "y",
            },
        )
        self.assertEqual(branch.status_code, 302)
        self.assertEqual(
            db.session.query(Branch).filter_by(name="Sucursal Prueba").count(), 1
        )

        banner = self.client.post(
            "/admin/carrusel/nuevo",
            data={
                "title": "Banner de prueba",
                "subtitle": "Contenido del carrusel",
                "image_url": "https://placehold.co/1600x600/0b5a4d/ffffff?text=Aduviri",
                "link_url": "/catalogo",
                "cta_label": "Comprar ahora",
                "sort_order": "1",
                "is_active": "y",
            },
        )
        self.assertEqual(banner.status_code, 302)
        self.assertEqual(
            db.session.query(Banner).filter_by(title="Banner de prueba").count(), 1
        )

        home = self.client.get("/")
        self.assertIn("Banner de prueba", home.get_data(as_text=True))
        self.assertIn("data-carousel", home.get_data(as_text=True))

    def test_admin_can_create_review(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/resenas/nueva",
            data={
                "product_id": str(self.product_id),
                "author_name": "Cliente Reseña",
                "rating": "5",
                "comment": "Muy buen producto.",
                "is_visible": "y",
            },
        )
        self.assertEqual(response.status_code, 302)
        review = db.session.query(Review).filter_by(author_name="Cliente Reseña").one()
        self.assertEqual(review.stars_label, "★★★★★")
        self.assertEqual(review.product.average_rating, 5.0)

    def test_admin_can_create_inventory_movement(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/inventario/nuevo",
            data={
                "product_id": str(self.product_id),
                "movement_type": "entrada",
                "quantity": "15",
                "reason": "Compra a proveedor",
                "note": "Reposición de prueba",
            },
        )
        self.assertEqual(response.status_code, 302)
        product = db.session.get(Product, self.product_id)
        self.assertEqual(product.stock, 115)

    def test_admin_can_create_customer(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/usuarios/nuevo",
            data={
                "full_name": "Nuevo Cliente",
                "email": "nuevo@test.com",
                "phone": "70000002",
                "address": "El Alto",
                "role": "customer",
                "password": "Cliente123!",
                "is_active": "y",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = db.session.query(User).filter_by(email="nuevo@test.com").one()
        self.assertTrue(user.check_password("Cliente123!"))

    def test_admin_can_create_order_with_items(self) -> None:
        self.login_admin()
        customer = db.session.query(User).filter_by(email="cliente@test.com").one()
        response = self.client.post(
            "/admin/pedidos/nuevo",
            data={
                "user_id": str(customer.id),
                "status": "pendiente",
                "payment_method": "efectivo",
                "delivery_city": "El Alto",
                "delivery_address": "Av. 6 de Marzo 1450",
                "delivery_reference": "Portón verde",
                "contact_phone": "71234567",
                "notes": "Pedido manual de prueba",
                "product_id": [str(self.product_id)],
                "quantity": ["2"],
            },
        )
        self.assertEqual(response.status_code, 302)

        order = db.session.query(Order).order_by(Order.id.desc()).first()
        self.assertEqual(order.user_id, customer.id)
        self.assertEqual(order.items[0].quantity, 2)
        self.assertEqual(order.subtotal, Decimal("17.00"))
        self.assertEqual(db.session.get(Product, self.product_id).stock, 98)

    def test_admin_can_delete_empty_category(self) -> None:
        self.login_admin()
        response = self.client.post(
            "/admin/categorias/nueva",
            data={
                "name": "Categoría Temporal",
                "description": "",
                "icon": "pill",
                "sort_order": "9",
                "is_active": "y",
            },
        )
        self.assertEqual(response.status_code, 302)
        category = db.session.query(Category).filter_by(name="Categoría Temporal").one()

        deleted = self.client.post(f"/admin/categorias/{category.id}/eliminar")
        self.assertEqual(deleted.status_code, 302)
        self.assertIsNone(db.session.get(Category, category.id))

    # -- API ---------------------------------------------------------------
    def test_public_api_endpoints(self) -> None:
        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["status"], "ok")

        products = self.client.get("/api/products?q=paracetamol")
        self.assertEqual(products.status_code, 200)
        payload = products.get_json()
        self.assertIsInstance(payload, list)
        self.assertEqual(payload[0]["name"], "Paracetamol 500 mg")

        categories = self.client.get("/api/categories")
        self.assertEqual(categories.status_code, 200)
        self.assertEqual(categories.get_json()[0]["slug"], "medicamentos")

    def test_stats_api_requires_admin_session(self) -> None:
        self.assertIn(self.client.get("/api/stats").status_code, (401, 403))

        self.login_admin()
        stats = self.client.get("/api/stats")
        self.assertEqual(stats.status_code, 200)
        self.assertIn("products_count", stats.get_json())


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
