"""CRUD del carrusel principal de la tienda."""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import or_, select

from ...extensions import db
from ...models import Banner
from ..common import admin_guard, paginate

bp = Blueprint("crudbanners", __name__, url_prefix="/admin/carrusel")


@bp.before_request
def _guard():
    return admin_guard()


def _apply(banner: Banner, form) -> None:
    banner.title = form.title.data.strip()
    banner.subtitle = (form.subtitle.data or "").strip() or None
    banner.image_url = (form.image_url.data or "").strip() or None
    banner.link_url = (form.link_url.data or "").strip() or None
    banner.cta_label = (form.cta_label.data or "").strip() or None
    banner.sort_order = form.sort_order.data if form.sort_order.data is not None else 0
    banner.is_active = bool(form.is_active.data)


@bp.route("/")
def index():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("estado") or "").strip()

    stmt = select(Banner)
    if q:
        term = f"%{q}%"
        stmt = stmt.where(or_(Banner.title.ilike(term), Banner.subtitle.ilike(term)))
    if status == "activos":
        stmt = stmt.where(Banner.is_active.is_(True))
    elif status == "inactivos":
        stmt = stmt.where(Banner.is_active.is_(False))

    pagination = paginate(stmt.order_by(Banner.sort_order, Banner.title), per_page=20)

    rows = [
        {
            "cells": [
                {
                    "kind": "media",
                    "title": banner.title,
                    "sub": banner.subtitle or "Sin subtítulo",
                    "image": banner.image_url,
                    "icon": "image",
                },
                {"kind": "text", "value": banner.cta_label or "—"},
                {"kind": "text", "value": banner.link_url or "—", "muted": True},
                {"kind": "text", "value": banner.sort_order},
                {
                    "kind": "badge",
                    "label": banner.status_label,
                    "class": banner.status_class,
                },
            ],
            "edit_url": url_for("crudbanners.edit", banner_id=banner.id),
            "delete_url": url_for("crudbanners.delete", banner_id=banner.id),
            "delete_confirm": f"¿Eliminar el banner «{banner.title}»?",
        }
        for banner in pagination.items
    ]

    return render_template(
        "admin/crud/list.html",
        title="Carrusel",
        subtitle="Diapositivas que se muestran en la página principal",
        icon="image",
        columns=[
            {"label": "Banner"},
            {"label": "Botón"},
            {"label": "Enlace"},
            {"label": "Orden"},
            {"label": "Estado"},
        ],
        rows=rows,
        filters=[
            {
                "name": "estado",
                "label": "Estado",
                "value": status,
                "options": [
                    {"value": "", "label": "Todos"},
                    {"value": "activos", "label": "Visibles"},
                    {"value": "inactivos", "label": "Ocultos"},
                ],
            }
        ],
        q=q,
        pagination=pagination,
        total=pagination.total,
        create_url=url_for("crudbanners.create"),
        create_label="Nuevo banner",
        read_label="banner",
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def create():
    from .forms import BannerForm

    form = BannerForm()
    if form.validate_on_submit():
        banner = Banner()
        _apply(banner, form)
        db.session.add(banner)
        db.session.commit()
        flash(f"Banner «{banner.title}» creado.", "success")
        return redirect(url_for("crudbanners.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Nuevo banner",
        subtitle="Agrega una diapositiva al carrusel de la tienda.",
        icon="image",
        is_new=True,
        back_url=url_for("crudbanners.index"),
        sections=[
            {
                "title": "Contenido del banner",
                "subtitle": "La imagen se carga desde una URL externa.",
                "fields": ["title", "subtitle", "image_url", "link_url", "cta_label", "sort_order", "is_active"],
            }
        ],
        preview_field="image_url",
    )


@bp.route("/<int:banner_id>/editar", methods=["GET", "POST"])
def edit(banner_id: int):
    from .forms import BannerForm

    banner = db.session.get(Banner, banner_id)
    if not banner:
        abort(404)

    form = BannerForm(obj=banner)
    if form.validate_on_submit():
        _apply(banner, form)
        db.session.commit()
        flash(f"Banner «{banner.title}» actualizado.", "success")
        return redirect(url_for("crudbanners.index"))

    return render_template(
        "admin/crud/form.html",
        form=form,
        title="Editar banner",
        subtitle=f"Actualiza la diapositiva «{banner.title}».",
        icon="image",
        is_new=False,
        record=banner,
        back_url=url_for("crudbanners.index"),
        sections=[
            {
                "title": "Contenido del banner",
                "subtitle": "La imagen se carga desde una URL externa.",
                "fields": ["title", "subtitle", "image_url", "link_url", "cta_label", "sort_order", "is_active"],
            }
        ],
        preview_field="image_url",
        meta=[
            ("Orden", str(banner.sort_order)),
            ("Creado", banner.created_at.strftime("%d/%m/%Y")),
        ],
    )


@bp.route("/<int:banner_id>/eliminar", methods=["POST"])
def delete(banner_id: int):
    banner = db.session.get(Banner, banner_id)
    if not banner:
        abort(404)
    title = banner.title
    db.session.delete(banner)
    db.session.commit()
    flash(f"Banner «{title}» eliminado.", "info")
    return redirect(url_for("crudbanners.index"))
