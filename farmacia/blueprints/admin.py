"""Panel administrativo: dashboard y guard de acceso.

Cada CRUD vive en ``farmacia/cruds/`` con su propio blueprint, rutas,
formularios y plantillas.
"""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from ..services import (
    dashboard_metrics,
    inventory_alerts,
    inventory_chart,
    recent_movements,
    recent_orders,
    status_counts,
)
from ..utils import long_date_label

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
def require_admin():
    if not current_user.is_authenticated:
        flash("Inicia sesión con una cuenta administradora.", "warning")
        return redirect(url_for("auth.login", next=request.full_path))
    if not current_user.is_admin:
        abort(403)
    return None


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
