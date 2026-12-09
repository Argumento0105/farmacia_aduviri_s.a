# Aduviri Farmacia · E-commerce de farmacia

Tienda en línea completa para **Aduviri S.A.**, una farmacia ubicada en El Alto (Bolivia).
Incluye catálogo de productos, carrito, checkout, cuentas de cliente y un panel
administrativo con control de inventario, pedidos y métricas de venta.

El proyecto está construido con **Flask + Flask-Ninja + SQLAlchemy + Alembic**, con una
interfaz en español, precios en bolivianos (Bs.) y diseño responsive.

> Proyecto académico desarrollado para **Aduviri S.A.**
> **Ingeniería de Sistemas · Universidad Pública de El Alto (UPEA) — 2026**

---

## Características

### Tienda
- Página de inicio con **carrusel administrable**, categorías, productos destacados y ofertas.
- Catálogo con búsqueda, filtros por categoría, ofertas y productos con receta.
- Ficha de producto con imagen por URL, presentación, laboratorio, proveedor,
  stock, descuentos y reseñas de clientes.
- Carrito de compras por sesión con control de cantidades.
- Checkout con datos de entrega, referencia, notas y método de pago
  (efectivo, QR o tarjeta).
- Envío gratis a partir de **Bs. 150**; caso contrario, **Bs. 10**.
- Registro e inicio de sesión de clientes.
- Área de cuenta: perfil editable, historial y detalle de pedidos.
- Página *Nosotros* con las sucursales activas de la farmacia.

### Panel administrativo · 10 CRUD completos
Cada módulo vive en su propia carpeta dentro de `farmacia/cruds/` y ofrece
listado con búsqueda, filtros, paginación, creación, edición y eliminación:

| # | Módulo | Carpeta | Ruta |
| --- | --- | --- | --- |
| 1 | Productos | `crudproductos` | `/admin/productos` |
| 2 | Categorías | `crudcategorias` | `/admin/categorias` |
| 3 | Proveedores | `crudproveedores` | `/admin/proveedores` |
| 4 | Inventario | `crudinventario` | `/admin/inventario` |
| 5 | Pedidos | `crudpedidos` | `/admin/pedidos` |
| 6 | Clientes | `crudclientes` | `/admin/usuarios` |
| 7 | Cupones | `crudcupones` | `/admin/cupones` |
| 8 | Reseñas | `crudresenas` | `/admin/resenas` |
| 9 | Carrusel | `crudbanners` | `/admin/carrusel` |
| 10 | Sucursales | `crudsucursales` | `/admin/sucursales` |

- Dashboard con métricas del mes, gráfico de movimientos de inventario,
  alertas de stock/vencimiento y pedidos recientes.
- Productos con **imagen mediante URL** y vista previa en el formulario.
- Inventario con ajustes de stock (entradas/salidas) y trazabilidad de movimientos.
- Pedidos editables con cálculo automático de totales y devolución de stock al cancelar.
- Acceso restringido por rol de administrador.

### API
- API documentada con **Flask-Ninja** (OpenAPI 3.1) en `/api/docs`.
- Endpoints de productos, categorías, carrito, salud del servicio y métricas.

---

## Tecnologías

| Capa | Herramienta |
| --- | --- |
| Framework web | Flask 3.1 |
| API + OpenAPI | Flask-Ninja 1.3 + Pydantic 2 |
| ORM | SQLAlchemy (Flask-SQLAlchemy) |
| Migraciones | Alembic (Flask-Migrate) |
| Autenticación | Flask-Login |
| Formularios / CSRF | Flask-WTF |
| Base de datos | SQLite por defecto · PostgreSQL opcional |
| Frontend | Jinja2 + CSS y JavaScript propios (sin frameworks) |

---

## Estructura del proyecto

```
ecomerce-farmacia/
├─ farmacia/
│  ├─ __init__.py          # Fábrica de la app, blueprints, filtros y errores
│  ├─ config.py            # Configuración y datos institucionales
│  ├─ extensions.py        # db, migrate, login_manager, csrf
│  ├─ models.py            # User, Category, Product, Supplier, Order, Coupon, Review, Banner, Branch…
│  ├─ forms.py             # Formularios de autenticación y checkout
│  ├─ services.py          # Métricas, alertas y datos del dashboard
│  ├─ utils.py             # Carrito, formato de dinero, slugs, helpers
│  ├─ api.py               # API Flask-Ninja + esquemas Pydantic
│  ├─ cli.py               # Comandos `seed` y `seed-extra`
│  ├─ blueprints/
│  │  ├─ main.py           # Tienda, catálogo, carrito y checkout
│  │  ├─ auth.py           # Login, registro y logout
│  │  ├─ account.py        # Cuenta de cliente y pedidos
│  │  └─ admin.py          # Dashboard + guard de acceso
│  ├─ cruds/               # 10 CRUD independientes (rutas + formularios)
│  │  ├─ common.py         # Guard, paginación y filtros compartidos
│  │  ├─ crudproductos/
│  │  ├─ crudcategorias/
│  │  ├─ crudproveedores/
│  │  ├─ crudinventario/
│  │  ├─ crudpedidos/
│  │  ├─ crudclientes/
│  │  ├─ crudcupones/
│  │  ├─ crudresenas/
│  │  ├─ crudbanners/
│  │  └─ crudsucursales/
│  ├─ templates/           # Vistas Jinja2 (main, auth, account, admin, errors)
│  └─ static/
│     ├─ css/              # base.css, store.css, admin.css
│     ├─ js/               # store.js, admin.js
│     └─ img/              # favicon.svg
├─ migrations/             # Migraciones Alembic
├─ instance/               # Base de datos SQLite (no versionar)
├─ tests/                  # Pruebas con unittest
├─ run.py                  # Punto de entrada de desarrollo
├─ wsgi.py                 # Punto de entrada para producción (WSGI)
├─ requirements.txt
└─ .env.example
```

---

## Requisitos

- Python **3.12** o superior
- `pip` y `venv`

---

## Instalación

### Instalación rápida en Windows (recomendada)

1. Instala **Python 3.12** marcando *Add python.exe to PATH*.
2. Doble clic en **`instalar.bat`** (crea el entorno, instala dependencias,
   genera `.env`, crea la base de datos y carga los datos demo).
3. Doble clic en **`iniciar.bat`** (abre <http://127.0.0.1:5000>).

La guía completa, con solución de problemas y opciones de puerto, está en
**[`LEEME.md`](LEEME.md)** (versión de bolsillo: [`LEEME.txt`](LEEME.txt)).

### Instalación manual paso a paso

### 1. Crear y activar el entorno virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar dependencias

```powershell
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Copia el archivo de ejemplo y ajusta la clave secreta:

```powershell
Copy-Item .env.example .env
```

Variables disponibles:

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `SECRET_KEY` | Clave para sesiones y CSRF | clave de desarrollo |
| `FLASK_APP` | App para el CLI de Flask | `run.py` |
| `FLASK_DEBUG` | Modo depuración | `1` |
| `DATABASE_URL` | Cadena de conexión (opcional) | SQLite en `instance/` |

Si no defines `DATABASE_URL`, se usa **SQLite** en `instance/farmacia.db`.
Para PostgreSQL:

```env
DATABASE_URL=postgresql+psycopg://usuario:clave@localhost:5432/aduviri_farmacia
```

### 4. Crear el esquema de base de datos

```powershell
.\.venv\Scripts\flask.exe --app run.py db upgrade
```

### 5. Cargar datos de demostración

```powershell
.\.venv\Scripts\flask.exe --app run.py seed
```

Esto crea 6 categorías, 38 productos, 8 cuentas y 11 pedidos con movimientos
de inventario de los últimos 12 meses, además de 8 proveedores, 4 cupones,
8 reseñas, 3 banners de carrusel y 3 sucursales.

Si tu base de datos ya tenía datos de una versión anterior, ejecuta solo los
datos complementarios (es idempotente y asigna imágenes URL a los productos):

```powershell
.\.venv\Scripts\flask.exe --app run.py seed-extra
```

### 5.1. Exportar el esquema para diagramas

Genera el SQL del esquema, un volcado completo y dos copias de la base SQLite:

```powershell
.\.venv\Scripts\python.exe scripts\exportar_bd.py
```

Los archivos quedan en `docs/bd/`:

| Archivo | Uso |
| --- | --- |
| `esquema.sql` | Pegar en drawSQL, dbdiagram, DBeaver, etc. para dibujar el modelo |
| `farmacia-demo-datos.sql` | Esquema + datos para importar en otro motor |
| `farmacia-demo.sqlite` | Abrir con DB Browser for SQLite o SQLiteStudio |
| `farmacia-esquema.sqlite` | Base vacía, solo con las 11 tablas |

### 6. Ejecutar la aplicación

```powershell
.\.venv\Scripts\flask.exe --app run.py run --debug
```

Abre <http://127.0.0.1:5000>.

---

## Cuentas de demostración

| Rol | Correo | Contraseña |
| --- | --- | --- |
| Administrador | `admin@aduvirisa.com` | `Admin123!` |
| Cliente | `cliente@demo.com` | `Demo123!` |

Panel administrativo: <http://127.0.0.1:5000/admin>
Documentación de la API: <http://127.0.0.1:5000/api/docs>

---

## API

La API está disponible bajo el prefijo `/api`:

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/api/health` | Estado del servicio |
| `GET` | `/api/products?q=&category=&limit=` | Listar/buscar productos activos |
| `GET` | `/api/products/<id>` | Detalle de un producto |
| `GET` | `/api/categories` | Categorías con conteo de productos |
| `GET` | `/api/cart` | Resumen del carrito de la sesión |
| `GET` | `/api/stats` | Métricas del panel (requiere sesión admin) |

La documentación interactiva (Swagger UI) está en `/api/docs/`.

---

## Pruebas

El proyecto incluye una suite ligera con `unittest` (sin dependencias extra).
Las pruebas usan una base de datos SQLite temporal, por lo que no afectan los
datos de demostración:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

---

## Reglas de negocio

- **Envío:** Bs. 10; gratis desde Bs. 150 de subtotal.
- **Stock:** se descuenta al confirmar el pedido y se devuelve al cancelarlo o eliminarlo.
- **Pedidos:** se pueden crear y editar desde el panel; el stock se recalcula por diferencia.
- **Receta:** los pedidos con medicamentos que la requieren piden confirmación
  del cliente al finalizar la compra.
- **Roles:** solo las cuentas con rol `admin` acceden al panel.
- **Estados de pedido:** pendiente → preparando → en camino → entregado;
  cancelado disponible mientras el pedido no esté cerrado.
- **Eliminaciones:** se bloquean las que romperían el historial (productos o
  categorías con pedidos/productos, proveedores con productos, cuentas con pedidos).

---

## Seguridad

- Contraseñas con hash (`werkzeug.security`).
- Protección CSRF en todos los formularios (Flask-WTF).
- Cookies de sesión `HttpOnly` y `SameSite=Lax`.
- Validación de redirecciones internas y control de acceso por rol.
- Cabeceras de seguridad básicas (`X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`).

---

## Producción

Para servir la aplicación con un servidor WSGI:

```powershell
pip install gunicorn   # o waitress en Windows
gunicorn -w 4 "wsgi:app"
```

Recuerda:
- Definir un `SECRET_KEY` robusto.
- Desactivar `FLASK_DEBUG`.
- Ejecutar `flask db upgrade` en el despliegue.
- Usar PostgreSQL para cargas reales.

### Publicar gratis en PythonAnywhere

La guía paso a paso, con los scripts listos, está en
[`DESPLIEGUE.md`](DESPLIEGUE.md). Resumen:

```bash
git clone https://github.com/Argumento0105/farmacia_aduviri_s.a.git ~/farmacia_aduviri_s.a
bash ~/farmacia_aduviri_s.a/deploy/pythonanywhere.sh
```

El script crea el entorno virtual, instala dependencias, genera el `.env`,
aplica las migraciones y carga los datos de demostración.

### Publicar gratis y permanente en Render + Neon

Render (plan Free) para la aplicación y Neon (plan Free) para PostgreSQL: sin
caducidad y sin pagar. La guía completa está en
[`docs/DESPLIEGUE-RENDER.md`](docs/DESPLIEGUE-RENDER.md) y el despliegue se define
en [`render.yaml`](render.yaml).

```powershell
# Crear el esquema y copiar los datos locales a Neon
$env:DATABASE_URL = "postgresql://...neon.tech/neondb?sslmode=require"
python scripts/migraciones.py
python scripts/importar_a_postgres.py --reemplazar
```

La aplicación detecta `DATABASE_URL` automáticamente; si no existe, usa SQLite
local en `instance/farmacia.db`.

---

## Créditos

Proyecto académico desarrollado para **Aduviri S.A.**

**Ingeniería de Sistemas · Universidad Pública de El Alto (UPEA)** — 2026
