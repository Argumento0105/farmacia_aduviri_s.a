"""Comandos de consola para preparar la base de datos de demostración."""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from decimal import Decimal

import click
from flask import Flask
from sqlalchemy import func, inspect, select

from .extensions import db
from .models import (
    Banner,
    Branch,
    Category,
    Coupon,
    Order,
    OrderItem,
    Product,
    Review,
    StockMovement,
    Supplier,
    User,
    utcnow,
)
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

SUPPLIERS = [
    {
        "name": "Laboratorios Bagó",
        "contact_name": "Lic. Ana Pérez",
        "phone": "71200100",
        "email": "ventas@bago.com.bo",
        "address": "La Paz, Bolivia",
        "notes": "Medicamentos de marca y genéricos. Entrega en 48 horas.",
    },
    {
        "name": "Lafar Bolivia",
        "contact_name": "Ing. Luis Rojas",
        "phone": "71200200",
        "email": "pedidos@lafar.com.bo",
        "address": "El Alto, Bolivia",
        "notes": "Analgésicos y tratamientos de venta libre.",
    },
    {
        "name": "Sigma Farmacéutica",
        "contact_name": "Lic. Carla Méndez",
        "phone": "71200300",
        "email": "contacto@sigma.com.bo",
        "address": "Santa Cruz, Bolivia",
        "notes": "Antibióticos y medicamentos bajo receta.",
    },
    {
        "name": "Distribuidora Vita",
        "contact_name": "Sr. Mario Quispe",
        "phone": "71200400",
        "email": "ventas@vita.com.bo",
        "address": "La Paz, Bolivia",
        "notes": "Vitaminas, suplementos y productos naturales.",
    },
    {
        "name": "Dermosalud Distribuciones",
        "contact_name": "Dra. Elena Vargas",
        "phone": "71200500",
        "email": "pedidos@dermosalud.com.bo",
        "address": "La Paz, Bolivia",
        "notes": "Dermocosmética, higiene y cuidado personal.",
    },
    {
        "name": "Babysoft Import",
        "contact_name": "Sra. Paola Ríos",
        "phone": "71200600",
        "email": "ventas@babysoft.com.bo",
        "address": "Cochabamba, Bolivia",
        "notes": "Pañales, fórmulas y cuidado del bebé.",
    },
    {
        "name": "MediHome Equipos",
        "contact_name": "Tec. Jorge Salazar",
        "phone": "71200700",
        "email": "soporte@medihome.com.bo",
        "address": "La Paz, Bolivia",
        "notes": "Equipos médicos con garantía y soporte técnico.",
    },
    {
        "name": "CuraMed Insumos",
        "contact_name": "Lic. Silvia Torrez",
        "phone": "71200800",
        "email": "ventas@curamed.com.bo",
        "address": "El Alto, Bolivia",
        "notes": "Insumos de primeros auxilios y protección.",
    },
]

LAB_SUPPLIERS = {
    "Bagó": "Laboratorios Bagó",
    "Bayer": "Laboratorios Bagó",
    "Boehringer": "Laboratorios Bagó",
    "Lafar": "Lafar Bolivia",
    "Sigma": "Sigma Farmacéutica",
    "Farmedical": "Sigma Farmacéutica",
    "Pharmavita": "Sigma Farmacéutica",
    "Vita": "Distribuidora Vita",
    "Labovida": "Distribuidora Vita",
    "Farmex": "Distribuidora Vita",
    "Natural Health": "Distribuidora Vita",
    "Dermosalud": "Dermosalud Distribuciones",
    "Asepxia": "Dermosalud Distribuciones",
    "Capil": "Dermosalud Distribuciones",
    "Oral Care": "Dermosalud Distribuciones",
    "Babysoft": "Babysoft Import",
    "Nutribaby": "Babysoft Import",
    "MediHome": "MediHome Equipos",
    "CuraMed": "CuraMed Insumos",
    "SafeHands": "CuraMed Insumos",
    "Aduviri": "CuraMed Insumos",
    "Gel": "CuraMed Insumos",
}

CATEGORY_IMAGES = {
    "medicamentos": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?auto=format&fit=crop&w=600&q=75",
    "vitaminas": "https://images.unsplash.com/photo-1471864190281-a93a3070b6de?auto=format&fit=crop&w=600&q=75",
    "cuidado-personal": "https://images.unsplash.com/photo-1556228720-195a672e8a03?auto=format&fit=crop&w=600&q=75",
    "bebe": "https://images.unsplash.com/photo-1515488042361-ee00e0ddd4e4?auto=format&fit=crop&w=600&q=75",
    "equipos": "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&w=600&q=75",
    "primeros-auxilios": "https://images.unsplash.com/photo-1587854692152-cbe660dbde88?auto=format&fit=crop&w=600&q=75",
}

BANNERS = [
    {
        "title": "Tu salud, primero.",
        "subtitle": "Medicamentos originales, vitaminas y cuidado personal con entrega a domicilio en El Alto.",
        "image_url": "https://images.unsplash.com/photo-1576091160550-2173dba999ef?auto=format&fit=crop&w=1600&q=80",
        "link_url": "/catalogo",
        "cta_label": "Comprar ahora",
        "sort_order": 1,
    },
    {
        "title": "Ofertas de la semana",
        "subtitle": "Descuentos en analgésicos, protectores solares y equipos para cuidar de tu familia.",
        "image_url": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?auto=format&fit=crop&w=1600&q=80",
        "link_url": "/catalogo?ofertas=1",
        "cta_label": "Ver ofertas",
        "sort_order": 2,
    },
    {
        "title": "Asesoría farmacéutica",
        "subtitle": "Nuestro equipo te acompaña en cada compra con atención cercana y profesional.",
        "image_url": "https://images.unsplash.com/photo-1587854692152-cbe660dbde88?auto=format&fit=crop&w=1600&q=80",
        "link_url": "/nosotros",
        "cta_label": "Conócenos",
        "sort_order": 3,
    },
]

BRANCHES = [
    {
        "name": "Sucursal Central",
        "address": "Av. 6 de Marzo N.º 1450, El Alto",
        "phone": "71234567",
        "schedule": "Lun. a Dom. · 08:00 a 22:00",
        "manager_name": "Lic. Ana Pérez",
        "notes": "Atención farmacéutica y entrega a domicilio.",
        "sort_order": 1,
    },
    {
        "name": "Sucursal Ceja",
        "address": "Av. Juan Pablo II, zona Ceja de El Alto",
        "phone": "72345678",
        "schedule": "Lun. a Sáb. · 08:30 a 21:00",
        "manager_name": "Lic. Carla Méndez",
        "notes": "Medicamentos bajo receta y control de presión arterial.",
        "sort_order": 2,
    },
    {
        "name": "Sucursal Ciudad Satélite",
        "address": "Calle 12, zona Ciudad Satélite, El Alto",
        "phone": "73456789",
        "schedule": "Lun. a Dom. · 09:00 a 21:30",
        "manager_name": "Lic. Silvia Torrez",
        "notes": "Cuidado personal, bebé y equipos médicos.",
        "sort_order": 3,
    },
]

COUPONS = [
    {
        "code": "ADUVIRI10",
        "description": "10% de descuento en tu compra",
        "discount_type": "percent",
        "value": "10.00",
        "min_purchase": "50.00",
        "days_from": -10,
        "days_until": 60,
        "max_uses": 500,
        "used_count": 42,
        "is_active": True,
    },
    {
        "code": "BIENVENIDA15",
        "description": "15% para nuevos clientes",
        "discount_type": "percent",
        "value": "15.00",
        "min_purchase": "80.00",
        "days_from": -30,
        "days_until": 120,
        "max_uses": 200,
        "used_count": 18,
        "is_active": True,
    },
    {
        "code": "ENVIOGRATIS",
        "description": "Envío gratis en compras mayores a Bs. 100",
        "discount_type": "fixed",
        "value": "10.00",
        "min_purchase": "100.00",
        "days_from": -5,
        "days_until": 45,
        "max_uses": None,
        "used_count": 7,
        "is_active": True,
    },
    {
        "code": "SALUD20",
        "description": "20% en vitaminas y suplementos",
        "discount_type": "percent",
        "value": "20.00",
        "min_purchase": "150.00",
        "days_from": -90,
        "days_until": -1,
        "max_uses": 100,
        "used_count": 100,
        "is_active": False,
    },
]

REVIEWS = [
    ("MED-001", "María Quispe", 5, "Excelente precio y llegó rápido. Siempre compro aquí.", True),
    ("MED-001", "Juan Mamani", 4, "Buen producto, la entrega tardó un poco pero todo bien.", True),
    ("VIT-001", "Ana Flores", 5, "La vitamina C se disuelve rápido y el sabor es agradable.", True),
    ("VIT-004", "Carlos Choque", 5, "Muy buena calidad, lo recomiendo para el corazón.", True),
    ("CUI-002", "Lucía Apaza", 4, "Protege bien del sol, no deja la piel grasosa.", True),
    ("BEB-001", "Roberto Nina", 5, "Pañales suaves y absorbentes. Mi bebé está feliz.", True),
    ("EQP-001", "Cliente Demo", 5, "El termómetro es preciso y fácil de usar.", True),
    ("AUX-001", "María Quispe", 4, "El botiquín trae lo necesario para emergencias.", False),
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


def _get_or_create(model, defaults: dict | None = None, **lookup):
    """Devuelve el registro que coincide con ``lookup`` o lo crea."""
    instance = db.session.scalar(select(model).filter_by(**lookup))
    if instance is not None:
        return instance
    params = dict(lookup)
    if defaults:
        params.update(defaults)
    instance = model(**params)
    db.session.add(instance)
    db.session.flush()
    return instance


def _seed_extras(now: datetime) -> None:
    """Proveedores, cupones, reseñas, banners y sucursales (idempotente)."""
    today = now.date()

    suppliers: dict[str, Supplier] = {}
    for data in SUPPLIERS:
        suppliers[data["name"]] = _get_or_create(
            Supplier,
            name=data["name"],
            defaults={
                "contact_name": data["contact_name"],
                "phone": data["phone"],
                "email": data["email"],
                "address": data["address"],
                "notes": data["notes"],
                "is_active": True,
            },
        )

    # Asigna proveedor e imagen URL a los productos que aún no los tengan.
    for product in db.session.scalars(select(Product)).unique().all():
        if not product.supplier_id:
            supplier_name = LAB_SUPPLIERS.get(product.laboratory or "")
            supplier = suppliers.get(supplier_name)
            if supplier is not None:
                product.supplier_id = supplier.id
        if not product.image_url and product.category is not None:
            product.image_url = CATEGORY_IMAGES.get(product.category.slug)

    for data in COUPONS:
        _get_or_create(
            Coupon,
            code=data["code"],
            defaults={
                "description": data["description"],
                "discount_type": data["discount_type"],
                "value": Decimal(data["value"]),
                "min_purchase": Decimal(data["min_purchase"]),
                "valid_from": today + timedelta(days=data["days_from"]),
                "valid_until": today + timedelta(days=data["days_until"]),
                "max_uses": data["max_uses"],
                "used_count": data["used_count"],
                "is_active": data["is_active"],
            },
        )

    products_by_sku = {
        product.sku: product
        for product in db.session.scalars(select(Product)).unique().all()
    }
    for sku, author, rating, comment, visible in REVIEWS:
        product = products_by_sku.get(sku)
        if product is None:
            continue
        _get_or_create(
            Review,
            product_id=product.id,
            author_name=author,
            defaults={
                "rating": rating,
                "comment": comment,
                "is_visible": visible,
            },
        )

    for data in BANNERS:
        _get_or_create(
            Banner,
            title=data["title"],
            defaults={
                "subtitle": data["subtitle"],
                "image_url": data["image_url"],
                "link_url": data["link_url"],
                "cta_label": data["cta_label"],
                "sort_order": data["sort_order"],
                "is_active": True,
            },
        )

    for data in BRANCHES:
        _get_or_create(
            Branch,
            name=data["name"],
            defaults={
                "address": data["address"],
                "phone": data["phone"],
                "schedule": data["schedule"],
                "manager_name": data["manager_name"],
                "notes": data["notes"],
                "sort_order": data["sort_order"],
                "is_active": True,
            },
        )

    db.session.flush()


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
    _seed_extras(now)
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

    @app.cli.command("seed-extra")
    def seed_extra_command() -> None:
        """Agrega proveedores, cupones, reseñas, banners y sucursales."""
        inspector = inspect(db.engine)
        if not inspector.has_table("suppliers"):
            click.echo(
                "La base de datos no tiene las tablas nuevas. Ejecuta primero:\n"
                "  flask --app run.py db upgrade"
            )
            raise SystemExit(1)

        _seed_extras(utcnow())
        db.session.commit()
        click.echo("Datos complementarios cargados correctamente:")
        click.echo("  · Proveedores, cupones, reseñas, banners y sucursales")
        click.echo("  · Imágenes URL y proveedor asignados a los productos existentes")
