"""Registro de los 10 CRUD del panel administrativo.

Cada CRUD vive en su propia carpeta (``crudproductos``, ``crudcategorias``,
etc.) con sus rutas, formularios y configuración de vistas.
"""
from __future__ import annotations

from flask import Flask

from .crudbanners import bp as banners_bp
from .crudcategorias import bp as categorias_bp
from .crudclientes import bp as clientes_bp
from .crudcupones import bp as cupones_bp
from .crudinventario import bp as inventario_bp
from .crudpedidos import bp as pedidos_bp
from .crudproductos import bp as productos_bp
from .crudproveedores import bp as proveedores_bp
from .crudresenas import bp as resenas_bp
from .crudsucursales import bp as sucursales_bp

CRUD_BLUEPRINTS = (
    productos_bp,
    categorias_bp,
    proveedores_bp,
    inventario_bp,
    pedidos_bp,
    clientes_bp,
    cupones_bp,
    resenas_bp,
    banners_bp,
    sucursales_bp,
)


def register_cruds(app: Flask) -> None:
    """Registra los diez módulos CRUD en la aplicación."""
    for blueprint in CRUD_BLUEPRINTS:
        app.register_blueprint(blueprint)
