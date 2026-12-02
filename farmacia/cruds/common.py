"""Utilidades compartidas por los CRUD del panel administrativo."""
from __future__ import annotations

from flask import abort, flash, redirect, request, url_for
from flask_login import current_user
from sqlalchemy import or_

from ..extensions import db


def admin_guard():
    """Protege todos los CRUD: sesión activa + rol administrador."""
    if not current_user.is_authenticated:
        flash("Inicia sesión con una cuenta administradora.", "warning")
        return redirect(url_for("auth.login", next=request.full_path))
    if not current_user.is_admin:
        abort(403)
    return None


def page_number() -> int:
    try:
        return max(int(request.args.get("page", 1)), 1)
    except (TypeError, ValueError):
        return 1


def paginate(stmt, per_page: int = 12):
    return db.paginate(stmt, page=page_number(), per_page=per_page, error_out=False)


def contains(term: str, *columns):
    """Filtro OR ``ILIKE`` para búsquedas sencillas."""
    like = f"%{term}%"
    return or_(*(column.ilike(like) for column in columns))
