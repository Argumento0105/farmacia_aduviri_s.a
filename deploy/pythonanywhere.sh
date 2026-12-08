#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Puesta en marcha de Farmacias Aduviri S.A. en PythonAnywhere.
#
# Uso, desde una consola Bash de PythonAnywhere:
#     bash ~/farmacia_aduviri_s.a/deploy/pythonanywhere.sh
#
# La primera vez clona el repositorio; las siguientes actualizan el código,
# las dependencias y la base de datos. Es seguro ejecutarlo varias veces.
# ---------------------------------------------------------------------------
set -euo pipefail

# Protección: este script debe correr en la consola Linux de PythonAnywhere.
case "$(uname -s 2>/dev/null || echo desconocido)" in
  MINGW*|MSYS*|CYGWIN*)
    echo "ERROR: estás en una terminal de Windows (Git Bash/MSYS)." >&2
    echo "Este script debe ejecutarse en la consola Bash de PythonAnywhere:" >&2
    echo "  https://www.pythonanywhere.com/user/TU_USUARIO/consoles/" >&2
    exit 1
    ;;
esac

REPO_URL="${REPO_URL:-https://github.com/Argumento0105/farmacia_aduviri_s.a.git}"
PROJECT_DIR="${PROJECT_DIR:-$HOME/farmacia_aduviri_s.a}"
VENV_NAME="${VENV_NAME:-farmacia-venv}"
VENV_DIR="$HOME/.virtualenvs/$VENV_NAME"

# PythonAnywhere permite elegir la versión de Python al crear la web.
# Se detecta la más moderna disponible; puedes forzarla con PYTHON_BIN=...
if [ -z "${PYTHON_BIN:-}" ]; then
  for candidate in python3.13 python3.12 python3.11 python3.10; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  done
fi

if [ -z "${PYTHON_BIN:-}" ]; then
  echo "ERROR: no se encontró un intérprete de Python 3.10 o superior." >&2
  exit 1
fi

echo "==> Python: $PYTHON_BIN"
echo "==> Proyecto: $PROJECT_DIR"
echo "==> Entorno virtual: $VENV_DIR"

# 1. Código -----------------------------------------------------------------
if [ -d "$PROJECT_DIR/.git" ]; then
  echo "==> Actualizando código desde GitHub…"
  git -C "$PROJECT_DIR" pull --ff-only
else
  echo "==> Clonando repositorio…"
  git clone "$REPO_URL" "$PROJECT_DIR"
fi

cd "$PROJECT_DIR"

# 2. Entorno virtual --------------------------------------------------------
if [ ! -d "$VENV_DIR" ]; then
  echo "==> Creando entorno virtual…"
  if command -v mkvirtualenv >/dev/null 2>&1; then
    mkvirtualenv --python="$PYTHON_BIN" "$VENV_NAME"
  else
    "$PYTHON_BIN" -m venv "$VENV_DIR"
  fi
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

echo "==> Instalando dependencias…"
python -m pip install --upgrade pip wheel >/dev/null
python -m pip install -r requirements.txt

# 3. Variables de entorno ---------------------------------------------------
# El .env NO se versiona: se genera aquí con una clave aleatoria.
if [ ! -f .env ]; then
  echo "==> Creando .env con una SECRET_KEY aleatoria…"
  SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
  cat > .env <<EOF
SECRET_KEY=$SECRET
FLASK_APP=run.py
FLASK_DEBUG=0
# PythonAnywhere sirve la aplicación por HTTPS.
SESSION_COOKIE_SECURE=1
EOF
  chmod 600 .env
else
  echo "==> .env existente: se conserva."
fi

# 4. Base de datos ----------------------------------------------------------
echo "==> Aplicando migraciones…"
export FLASK_APP=run.py
flask db upgrade

echo "==> Cargando datos de demostración (solo si la base está vacía)…"
flask seed

echo ""
echo "=========================================================="
echo " Proyecto listo en: $PROJECT_DIR"
echo " Entorno virtual  : $VENV_DIR"
echo ""
echo " Falta configurar la pestaña Web de PythonAnywhere:"
echo "   1. Add a new web app -> Manual configuration -> Python ${PYTHON_BIN#python}"
echo "   2. Source code      : $PROJECT_DIR"
echo "   3. Working directory: $PROJECT_DIR"
echo "   4. Virtualenv       : $VENV_DIR"
echo "   5. Editar el archivo WSGI con deploy/pythonanywhere_wsgi.py"
echo "   6. Static files: URL /static/ -> $PROJECT_DIR/farmacia/static/"
echo "   7. Security -> activar Force HTTPS"
echo "   8. Pulsar Reload y abrir https://TU_USUARIO.pythonanywhere.com"
echo "=========================================================="
