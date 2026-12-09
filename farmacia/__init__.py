"""Fábrica de la aplicación Farmacia Aduviri."""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, render_template, request, url_for
from flask_login import current_user

from .config import Config
from .extensions import csrf, db, login_manager, migrate
from .models import ORDER_STATUSES, User
from .utils import (
    cart_count as get_cart_count,
    date_label,
    datetime_label,
    get_nav_categories,
    long_date_label,
    money,
)


def normalize_database_url(url: str) -> str:
    """Adapta la URL de conexión que entregan Render y Neon a SQLAlchemy 2.

    Tolera los errores de copiado más habituales al pegar la variable en un
    panel web (comillas, espacios, el nombre de la variable incluido).

    - ``postgres://`` (prefijo antiguo de Render) se traduce a ``postgresql+psycopg://``.
    - ``postgresql://`` se fuerza al driver psycopg 3.
    - Se exige TLS cuando la base no está en localhost.
    """
    url = (url or "").strip()

    # Comillas alrededor del valor: DATABASE_URL="postgresql://..."
    for comilla in ('"', "'"):
        if len(url) > 1 and url.startswith(comilla) and url.endswith(comilla):
            url = url[1:-1].strip()

    # Pegado accidental del par completo: DATABASE_URL=postgresql://...
    if "://" in url and "=" in url:
        prefijo, resto = url.split("=", 1)
        if prefijo.strip().upper().startswith("DATABASE_URL"):
            url = resto.strip().strip('"').strip("'")

    if not url:
        raise ValueError("DATABASE_URL está vacía.")

    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]

    if url.startswith("postgresql+psycopg://") and "sslmode=" not in url:
        is_local = any(host in url for host in ("@localhost", "@127.0.0.1", "@db:"))
        if not is_local:
            separator = "&" if "?" in url else "?"
            url = f"{url}{separator}sslmode=require"

    if "://" not in url:
        raise ValueError(
            "DATABASE_URL no parece una URL de conexión válida. "
            "Debe empezar por postgresql:// (sin comillas ni espacios)."
        )
    return url


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    # Base de datos: SQLite local por defecto, PostgreSQL opcional por variable.
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        database_url = os.getenv("DATABASE_URL")
        if not database_url or not database_url.strip():
            if os.getenv("RENDER"):
                raise RuntimeError(
                    "Falta DATABASE_URL. Configura la cadena de Neon (la que lleva "
                    "-pooler) en Render > Environment. SQLite no sirve aquí porque "
                    "el disco de Render es temporal."
                )
            db_path = Path(app.instance_path) / "farmacia.db"
            database_url = f"sqlite:///{db_path.as_posix()}"
        try:
            app.config["SQLALCHEMY_DATABASE_URI"] = normalize_database_url(database_url)
        except ValueError as exc:
            raise RuntimeError(f"DATABASE_URL inválida: {exc}") from exc

    # Ajustes de conexión para PostgreSQL (Neon): el pooler (PgBouncer en modo
    # transacción) no admite sentencias preparadas con nombre, y el compute se
    # suspende por inactividad, así que conviene reciclar el pool.
    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("postgresql+psycopg"):
        opciones = dict(app.config.get("SQLALCHEMY_ENGINE_OPTIONS") or {})
        opciones.setdefault("pool_pre_ping", True)
        opciones.setdefault("pool_recycle", 300)
        opciones.setdefault("connect_args", {})["prepare_threshold"] = None
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = opciones

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    # Extensiones
    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Inicia sesión para continuar."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id: str):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    # Blueprints
    from .blueprints.account import account_bp
    from .blueprints.admin import admin_bp
    from .blueprints.auth import auth_bp
    from .blueprints.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(admin_bp)

    # CRUD del panel: un paquete independiente por módulo.
    from .cruds import register_cruds

    register_cruds(app)

    # API OpenAPI con Flask-Ninja
    from .api import init_api

    init_api(app)

    # Comandos de consola
    from .cli import register_cli

    register_cli(app)

    # Filtros y variables globales de Jinja
    app.jinja_env.filters["money"] = money
    app.jinja_env.filters["date_label"] = date_label
    app.jinja_env.filters["datetime_label"] = datetime_label
    app.jinja_env.filters["long_date_label"] = long_date_label
    app.jinja_env.globals["order_statuses"] = ORDER_STATUSES

    @app.template_global()
    def page_url(page: int) -> str:
        """Mantiene los filtros activos al cambiar de página en un CRUD."""
        args = request.args.to_dict(flat=True)
        args["page"] = page
        return url_for(request.endpoint or "main.index", **args)

    @app.context_processor
    def inject_globals():
        return {
            "cart_count": get_cart_count(),
            "nav_categories": get_nav_categories(),
            "current_user": current_user,
            "brand": app.config["BRAND_NAME"],
            "brand_legal": app.config["BRAND_LEGAL_NAME"],
            "brand_tagline": app.config["BRAND_TAGLINE"],
            "brand_phone": app.config["BRAND_PHONE"],
            "brand_email": app.config["BRAND_EMAIL"],
            "brand_address": app.config["BRAND_ADDRESS"],
            "brand_schedule": app.config["BRAND_SCHEDULE"],
            "university": app.config["UNIVERSITY"],
            "career": app.config["CAREER"],
            "current_year": __import__("datetime").date.today().year,
            "today_label": long_date_label(),
        }

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    return app
