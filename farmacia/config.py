"""Configuración central de Farmacia Aduviri."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Configuración base, sobreescribible con variables de entorno."""

    SECRET_KEY = os.getenv("SECRET_KEY", "aduviri-dev-secret-cambiar-en-produccion")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Sesiones y formularios
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0").lower() in {"1", "true", "yes"}
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_DURATION = 60 * 60 * 24 * 14
    WTF_CSRF_TIME_LIMIT = None

    # Reglas de negocio de la tienda
    ITEMS_PER_PAGE = 9
    ADMIN_ITEMS_PER_PAGE = 12
    DELIVERY_FEE = 10.0
    FREE_DELIVERY_THRESHOLD = 150.0

    # Datos institucionales
    BRAND_NAME = "Aduviri"
    BRAND_LEGAL_NAME = "Aduviri S.A."
    BRAND_TAGLINE = "Tu salud, primero."
    BRAND_PHONE = "+591 712 34567"
    BRAND_EMAIL = "contacto@aduvirisa.com"
    BRAND_ADDRESS = "Av. 6 de Marzo N.º 1450, El Alto - Bolivia"
    BRAND_SCHEDULE = "Lun. a Dom. · 08:00 a 22:00"
    UNIVERSITY = "Universidad Pública de El Alto (UPEA)"
    CAREER = "Ingeniería de Sistemas"
