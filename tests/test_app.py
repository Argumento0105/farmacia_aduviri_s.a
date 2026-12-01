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
from farmacia.models import Category, Order, Product, User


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
        response = self.client.post(f"/admin/usuarios/{admin.id}/estado", data={})
        self.assertEqual(response.status_code, 302)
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
