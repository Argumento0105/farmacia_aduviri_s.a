"""Comandos de consola para preparar la base de datos de demostración."""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from decimal import Decimal

import click
from flask import Flask
from sqlalchemy import func, inspect, select

from .extensions import db
from .models import Category, Order, OrderItem, Product, StockMovement, User, utcnow
from .utils import slugify

CATEGORIES = [
    {
        "name": "Medicamentos",
        "slug": "medicamentos",
        "icon": "pill",
        "description": "Analgésicos, antibióticos y tratamientos de venta bajo receta.",
    },
    {
        "name": "Vitaminas",
        "slug": "vitaminas",
        "icon": "capsule",
        "description": "Suplementos y vitaminas para fortalecer tu sistema inmune.",
    },
    {
        "name": "Cuidado personal",
        "slug": "cuidado-personal",
        "icon": "heart",
        "description": "Dermocosmética, higiene y cuidado diario para toda la familia.",
    },
    {
        "name": "Bebé",
        "slug": "bebe",
        "icon": "baby",
        "description": "Pañales, fórmulas y cuidado especializado para los más pequeños.",
    },
    {
        "name": "Equipos médicos",
        "slug": "equipos",
        "icon": "activity",
        "description": "Instrumentos y dispositivos para monitorear tu salud en casa.",
    },
    {
        "name": "Primeros auxilios",
        "slug": "primeros-auxilios",
        "icon": "first-aid",
        "description": "Insumos para curaciones y emergencias en el hogar.",
    },
]

# (sku, nombre, categoría, presentación, laboratorio, precio, precio anterior,
#  stock, stock mínimo, receta, destacado, días para vencer)
PRODUCTS = [
    ("MED-001", "Paracetamol 500 mg", "medicamentos", "Caja x 20 tabletas", "Bagó", "8.50", "10.00", 240, 30, False, True, 420),
    ("MED-002", "Ibuprofeno 400 mg", "medicamentos", "Caja x 20 tabletas", "Lafar", "12.00", None, 18, 25, False, True, 300),
    ("MED-003", "Amoxicilina 500 mg", "medicamentos", "Caja x 21 cápsulas", "Sigma", "25.00", None, 96, 20, True, False, 210),
    ("MED-004", "Loratadina 10 mg", "medicamentos", "Caja x 10 tabletas", "Bagó", "10.00", None, 12, 15, False, False, 150),
    ("MED-005", "Omeprazol 20 mg", "medicamentos", "Caja x 14 cápsulas", "Lafar", "18.50", None, 140, 25, False, False, 330),
    ("MED-006", "Enalapril 10 mg", "medicamentos", "Caja x 30 tabletas", "Farmedical", "16.00", None, 55, 15, True, False, 260),
    ("MED-007", "Metformina 850 mg", "medicamentos", "Caja x 30 tabletas", "Sigma", "20.00", None, 32, 15, True, False, 280),
    ("MED-008", "Salbutamol inhalador 100 mcg", "medicamentos", "Aerosol x 200 dosis", "Boehringer", "38.00", None, 14, 10, True, True, 240),
    ("MED-009", "Suero oral 75 mEq", "medicamentos", "Sachet x 1 litro", "Vita", "7.50", None, 8, 15, False, False, 18),
    ("MED-010", "Alcohol en gel 70%", "medicamentos", "Frasco x 500 ml", "Gel", "15.00", None, 5, 12, False, False, 24),
    ("MED-011", "Jarabe para la tos 120 ml", "medicamentos", "Frasco x 120 ml", "Pharmavita", "21.00", None, 12, 10, False, False, 5),
    ("VIT-001", "Vitamina C 1 g", "vitaminas", "Tubo x 10 efervescentes", "Bayer", "25.00", "29.00", 64, 20, False, True, 360),
    ("VIT-002", "Complejo B", "vitaminas", "Caja x 30 tabletas", "Labovida", "22.00", None, 48, 15, False, False, 400),
    ("VIT-003", "Vitamina D3 2000 UI", "vitaminas", "Caja x 30 cápsulas", "Farmex", "35.00", None, 30, 12, False, False, 380),
    ("VIT-004", "Omega 3 1000 mg", "vitaminas", "Frasco x 60 cápsulas", "Natural Health", "58.00", None, 26, 10, False, True, 300),
    ("VIT-005", "Multivitamínico infantil", "vitaminas", "Jarabe x 150 ml", "Pharmavita", "32.00", None, 40, 12, False, False, 200),
    ("CUI-001", "Gel antibacterial 250 ml", "cuidado-personal", "Frasco x 250 ml", "Asepxia", "18.00", "22.00", 85, 20, False, True, 500),
    ("CUI-002", "Protector solar SPF 50", "cuidado-personal", "Frasco x 120 ml", "Dermosalud", "78.00", "95.00", 22, 10, False, True, 450),
    ("CUI-003", "Crema hidratante facial", "cuidado-personal", "Pote x 50 g", "Dermosalud", "42.00", None, 30, 10, False, False, 420),
    ("CUI-004", "Shampoo anticaspa 400 ml", "cuidado-personal", "Frasco x 400 ml", "Capil", "38.00", "45.00", 25, 10, False, False, 500),
    ("CUI-005", "Cepillo dental suave", "cuidado-personal", "Unidad", "Oral Care", "14.00", None, 44, 15, False, False, 900),
    ("CUI-006", "Jabón neutro 100 g", "cuidado-personal", "Unidad x 100 g", "Dermosalud", "9.50", None, 90, 20, False, False, 700),
    ("BEB-001", "Pañales talla M x 30", "bebe", "Paquete x 30 unidades", "Babysoft", "65.00", "75.00", 40, 12, False, True, 800),
    ("BEB-002", "Fórmula infantil 400 g", "bebe", "Lata x 400 g", "Nutribaby", "89.00", None, 26, 10, False, False, 300),
    ("BEB-003", "Toallitas húmedas x 80", "bebe", "Paquete x 80 unidades", "Babysoft", "22.00", None, 55, 15, False, False, 500),
    ("BEB-004", "Crema para pañal 100 g", "bebe", "Tubo x 100 g", "Nutribaby", "28.00", None, 34, 10, False, False, 400),
    ("EQP-001", "Termómetro digital", "equipos", "Unidad", "MediHome", "45.00", "55.00", 15, 8, False, True, 1200),
    ("EQP-002", "Oxímetro de pulso", "equipos", "Unidad", "MediHome", "180.00", None, 8, 10, False, False, 1000),
    ("EQP-003", "Nebulizador portátil", "equipos", "Unidad", "MediHome", "260.00", None, 6, 5, False, False, 900),
    ("EQP-004", "Tensiómetro digital de brazo", "equipos", "Unidad", "MediHome", "320.00", None, 4, 5, False, False, 900),
    ("AUX-001", "Botiquín básico", "primeros-auxilios", "Estuche x 1 unidad", "Aduviri", "95.00", "115.00", 10, 6, False, True, 600),
    ("AUX-002", "Gasas estériles x 10", "primeros-auxilios", "Paquete x 10 unidades", "CuraMed", "9.00", None, 200, 30, False, False, 28),
    ("AUX-003", "Vendas elásticas 10 cm", "primeros-auxilios", "Unidad", "CuraMed", "12.00", None, 9, 10, False, False, 500),
    ("AUX-004", "Agua oxigenada 10 vol", "primeros-auxilios", "Frasco x 500 ml", "CuraMed", "8.00", None, 20, 10, False, False, 60),
    ("AUX-005", "Guantes de nitrilo x 100", "primeros-auxilios", "Caja x 100 unidades", "SafeHands", "55.00", None, 18, 8, False, False, 700),
    ("AUX-006", "Mascarillas quirúrgicas x 50", "primeros-auxilios", "Caja x 50 unidades", "SafeHands", "30.00", None, 70, 15, False, False, 400),
    ("AUX-007", "Solución fisiológica 500 ml", "primeros-auxilios", "Frasco x 500 ml", "CuraMed", "10.00", None, 8, 12, False, False, 90),
    ("AUX-008", "Mascarillas N95 x 10", "primeros-auxilios", "Paquete x 10 unidades", "SafeHands", "35.00", None, 0, 5, False, False, 300),
]

CUSTOMERS = [
    ("Cliente Demo", "cliente@demo.com", "71234567", "Av. 6 de Marzo N.º 1450, El Alto"),
    ("María Quispe Mamani", "maria.quispe@demo.com", "72345678", "Zona Villa Dolores, calle 4, El Alto"),
    ("Juan Mamani Choque", "juan.mamani@demo.com", "73456789", "Zona 16 de Julio, av. Juan Pablo II, El Alto"),
    ("Ana Flores Apaza", "ana.flores@demo.com", "74567890", "Zona Ciudad Satélite, calle 12, El Alto"),
    ("Carlos Choque Nina", "carlos.choque@demo.com", "75678901", "Zona Río Seco, calle 8, El Alto"),
    ("Lucía Apaza Vargas", "lucia.apaza@demo.com", "76789012", "Zona Santiago de Lacaya, El Alto"),
    ("Roberto Nina Callisaya", "roberto.nina@demo.com", "77890123", "Zona Ceja de El Alto, av. 6 de Marzo"),
]


def _description(name: str, presentation: str, laboratory: str, category: str) -> str:
    if category == "equipos":
        return (
            f"{name} de {laboratory}. Presentación: {presentation}. "
            "Equipo de uso doméstico para el monitoreo de la salud, con instructivo "
            "de uso y garantía de la tienda. Consulta a nuestro equipo farmacéutico "
            "si necesitas orientación."
        )
    if category == "bebe":
        return (
            f"{name} de {laboratory}. Presentación: {presentation}. "
            "Producto pensado para el cuidado diario del bebé, elaborado con "
            "materiales suaves y de calidad. Mantén fuera del alcance de los niños."
        )
    return (
        f"{name} de {laboratory}. Presentación: {presentation}. "
        "Producto original con registro sanitario vigente. Conserva en un lugar "
        "fresco y seco. Ante cualquier duda, consulta con tu médico o con nuestro "
        "equipo farmacéutico antes de usarlo."
    )


def _seed_users(now: datetime) -> dict[str, User]:
    admin = User(
        full_name="Administrador Aduviri",
        email="admin@aduvirisa.com",
        phone="70011223",
        address="Av. 6 de Marzo N.º 1450, El Alto",
        role="admin",
        is_active=True,
        created_at=now - timedelta(days=420),
        last_login_at=now - timedelta(hours=2),
    )
    admin.set_password("Admin123!")
    db.session.add(admin)

    users: dict[str, User] = {"admin": admin}
    for index, (name, email, phone, address) in enumerate(CUSTOMERS):
        user = User(
            full_name=name,
            email=email,
            phone=phone,
            address=address,
            role="customer",
            is_active=True,
            created_at=now - timedelta(days=300 - index * 22),
            last_login_at=now - timedelta(days=index),
        )
        user.set_password("Demo123!")
        db.session.add(user)
        users[email] = user

    db.session.flush()
    return users


def _seed_orders(now: datetime, users: dict[str, User], products: dict[str, Product]) -> None:
    definitions = [
        {
            "user": "cliente@demo.com",
            "status": "pendiente",
            "days_ago": 0,
            "hours_ago": 2,
            "payment": "qr",
            "items": [("MED-003", 1), ("MED-001", 2)],
            "notes": "Por favor llamar al llegar al portón.",
        },
        {
            "user": "maria.quispe@demo.com",
            "status": "preparando",
            "days_ago": 0,
            "hours_ago": 5,
            "payment": "efectivo",
            "items": [("VIT-001", 1), ("CUI-001", 2)],
        },
        {
            "user": "juan.mamani@demo.com",
            "status": "en_camino",
            "days_ago": 0,
            "hours_ago": 8,
            "payment": "efectivo",
            "items": [("EQP-001", 1), ("AUX-002", 2)],
        },
        {
            "user": "ana.flores@demo.com",
            "status": "entregado",
            "days_ago": 1,
            "hours_ago": 4,
            "payment": "qr",
            "items": [("BEB-001", 1), ("BEB-003", 2)],
        },
        {
            "user": "carlos.choque@demo.com",
            "status": "entregado",
            "days_ago": 2,
            "hours_ago": 6,
            "payment": "tarjeta",
            "items": [("MED-006", 2), ("MED-005", 1)],
        },
        {
            "user": "lucia.apaza@demo.com",
            "status": "entregado",
            "days_ago": 4,
            "hours_ago": 3,
            "payment": "efectivo",
            "items": [("CUI-002", 1), ("CUI-003", 1)],
        },
        {
            "user": "roberto.nina@demo.com",
            "status": "cancelado",
            "days_ago": 6,
            "hours_ago": 7,
            "payment": "qr",
            "items": [("VIT-005", 1)],
        },
        {
            "user": "cliente@demo.com",
            "status": "entregado",
            "days_ago": 9,
            "hours_ago": 5,
            "payment": "tarjeta",
            "items": [("VIT-003", 1), ("VIT-004", 1)],
        },
        {
            "user": "maria.quispe@demo.com",
            "status": "entregado",
            "days_ago": 14,
            "hours_ago": 2,
            "payment": "efectivo",
            "items": [("AUX-001", 1), ("AUX-003", 2)],
        },
        {
            "user": "juan.mamani@demo.com",
            "status": "entregado",
            "days_ago": 20,
            "hours_ago": 6,
            "payment": "qr",
            "items": [("BEB-002", 1), ("BEB-001", 1)],
        },
        {
            "user": "ana.flores@demo.com",
            "status": "entregado",
            "days_ago": 30,
            "hours_ago": 4,
            "payment": "efectivo",
            "items": [("MED-008", 1), ("MED-001", 3)],
        },
    ]

    for index, definition in enumerate(definitions, start=1):
        created_at = now - timedelta(days=definition["days_ago"], hours=definition["hours_ago"])
        user = users[definition["user"]]
        order = Order(
            code=f"ADV-{created_at.year}-{1000 + index}",
            user_id=user.id,
            status=definition["status"],
            subtotal=Decimal("0.00"),
            delivery_fee=Decimal("0.00"),
            total=Decimal("0.00"),
            payment_method=definition["payment"],
            delivery_address=user.address or "El Alto",
            delivery_city="El Alto",
            delivery_reference="Entrega en puerta principal",
            contact_phone=user.phone or "70000000",
            notes=definition.get("notes"),
            prescription_confirmed=any(products[sku].requires_prescription for sku, _ in definition["items"]),
            created_at=created_at,
            updated_at=created_at,
        )
        subtotal = Decimal("0.00")
        for sku, quantity in definition["items"]:
            product = products[sku]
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
            db.session.add(
                StockMovement(
                    product_id=product.id,
                    user_id=user.id,
                    quantity_change=-quantity,
                    reason="Venta",
                    note=f"Pedido {order.code}",
                    created_at=created_at,
                )
            )
        order.subtotal = subtotal
        order.delivery_fee = Decimal("0.00") if subtotal >= Decimal("150.00") else Decimal("10.00")
        order.total = subtotal + order.delivery_fee
        db.session.add(order)

    db.session.flush()


def _seed_movements(now: datetime, products: list[Product]) -> None:
    rng = random.Random(42)
    for month_offset in range(12):
        month_start = (now.replace(day=1) - timedelta(days=month_offset * 30)).replace(day=1)
        for _ in range(2):
            product = rng.choice(products)
            quantity = rng.randint(25, 110)
            movement_at = month_start + timedelta(days=rng.randint(1, 20), hours=rng.randint(8, 18))
            if movement_at > now:
                movement_at = now - timedelta(hours=rng.randint(1, 48))
            db.session.add(
                StockMovement(
                    product_id=product.id,
                    user_id=None,
                    quantity_change=quantity,
                    reason="Compra a proveedor",
                    note="Reposición mensual de inventario",
                    created_at=movement_at,
                )
            )
        for _ in range(2):
            product = rng.choice(products)
            quantity = rng.randint(8, 55)
            movement_at = month_start + timedelta(days=rng.randint(1, 20), hours=rng.randint(8, 18))
            if movement_at > now:
                movement_at = now - timedelta(hours=rng.randint(1, 48))
            db.session.add(
                StockMovement(
                    product_id=product.id,
                    user_id=None,
                    quantity_change=-quantity,
                    reason="Venta",
                    note="Salida histórica de inventario",
                    created_at=movement_at,
                )
            )


def _seed(now: datetime) -> None:
    categories: dict[str, Category] = {}
    for index, data in enumerate(CATEGORIES):
        category = Category(
            name=data["name"],
            slug=data["slug"],
            description=data["description"],
            icon=data["icon"],
            sort_order=index,
            is_active=True,
        )
        db.session.add(category)
        categories[data["slug"]] = category
    db.session.flush()

    products: dict[str, Product] = {}
    product_list: list[Product] = []
    rng = random.Random(7)
    for index, row in enumerate(PRODUCTS):
        (
            sku,
            name,
            category_slug,
            presentation,
            laboratory,
            price,
            compare_at_price,
            stock,
            min_stock,
            requires_prescription,
            is_featured,
            expiry_days,
        ) = row
        created_at = now - timedelta(days=rng.randint(1, 170), hours=rng.randint(1, 20))
        product = Product(
            sku=sku,
            name=name,
            slug=slugify(name),
            description=_description(name, presentation, laboratory, category_slug),
            category_id=categories[category_slug].id,
            laboratory=laboratory,
            presentation=presentation,
            price=Decimal(price),
            compare_at_price=Decimal(compare_at_price) if compare_at_price else None,
            stock=stock,
            min_stock=min_stock,
            expiry_date=date.today() + timedelta(days=expiry_days),
            requires_prescription=requires_prescription,
            is_featured=is_featured,
            is_active=True,
            created_at=created_at,
            updated_at=created_at,
        )
        db.session.add(product)
        products[sku] = product
        product_list.append(product)
    db.session.flush()

    users = _seed_users(now)
    _seed_orders(now, users, products)
    _seed_movements(now, product_list)
    db.session.commit()


def register_cli(app: Flask) -> None:
    @app.cli.command("seed")
    def seed_command() -> None:
        """Carga categorías, productos, usuarios y pedidos de demostración."""
        inspector = inspect(db.engine)
        if not inspector.has_table("users"):
            click.echo(
                "La base de datos no tiene tablas. Ejecuta primero:\n"
                "  flask --app run.py db upgrade"
            )
            raise SystemExit(1)

        if (db.session.scalar(select(func.count(User.id))) or 0) > 0:
            click.echo("La base de datos ya contiene datos. No se realizaron cambios.")
            click.echo("Usuarios de acceso: admin@aduvirisa.com / Admin123! y cliente@demo.com / Demo123!")
            return

        _seed(utcnow())
        click.echo("Datos de demostración cargados correctamente.")
        click.echo("")
        click.echo("  Panel admin : /admin")
        click.echo("  Admin       : admin@aduvirisa.com / Admin123!")
        click.echo("  Cliente     : cliente@demo.com / Demo123!")
        click.echo("  API docs    : /api/docs")
