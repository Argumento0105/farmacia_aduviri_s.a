"""Autenticación de clientes y administradores."""
from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import func, select

from ..extensions import db
from ..forms import LoginForm, RegisterForm
from ..models import User
from ..utils import is_safe_url, touch_login

auth_bp = Blueprint("auth", __name__)


def _safe_next(default: str) -> str:
    target = request.args.get("next") or request.form.get("next")
    if is_safe_url(target):
        return target
    return default


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard") if current_user.is_admin else url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = db.session.scalar(
            select(User).where(func.lower(User.email) == email)
        )
        if not user or not user.check_password(form.password.data):
            flash("Correo o contraseña incorrectos. Verifica tus datos.", "danger")
        elif not user.is_active:
            flash("Tu cuenta está desactivada. Contacta a la farmacia.", "danger")
        else:
            login_user(user, remember=bool(form.remember.data))
            touch_login(user)
            flash(f"¡Bienvenido de nuevo, {user.first_name}!", "success")
            default = url_for("admin.dashboard") if user.is_admin else url_for("main.index")
            return redirect(_safe_next(default))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/registro", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        existing = db.session.scalar(
            select(User).where(func.lower(User.email) == email)
        )
        if existing:
            form.email.errors.append("Ya existe una cuenta con este correo.")
        else:
            user = User(
                full_name=form.full_name.data.strip(),
                email=email,
                phone=(form.phone.data or "").strip() or None,
                address=(form.address.data or "").strip() or None,
                role="customer",
                is_active=True,
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Tu cuenta fue creada. ¡Gracias por elegir Aduviri!", "success")
            return redirect(_safe_next(url_for("main.index")))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Cerraste sesión correctamente.", "info")
    return redirect(url_for("main.index"))
