# Despliegue gratuito y permanente en Render + Neon

Esta guía publica **Farmacias Aduviri** sin fecha de vencimiento y sin pagar:

| Pieza | Servicio | Costo | Caduca |
|---|---|---|---|
| Aplicación Flask | **Render** (plan Free) | $0 | No (solo se duerme sin visitas) |
| Base de datos PostgreSQL | **Neon** (plan Free) | $0 | No (despierta sola) |

> **Por qué no usar el PostgreSQL gratuito de Render:** caduca a los **30 días** y se
> borra a los 44. Por eso la base va en Neon, que no expira.

Archivos ya preparados en el repositorio:

- `render.yaml` — define el servicio web, el comando de arranque y las variables.
- `requirements.txt` — incluye `gunicorn` y `psycopg[binary]`.
- `farmacia/__init__.py` — `normalize_database_url()` acepta las cadenas de Render/Neon.
- `scripts/importar_a_postgres.py` — copia tus datos de SQLite a PostgreSQL.
- Las migraciones ya generan DDL válido para PostgreSQL (probado con `flask db upgrade --sql`).

---

## Paso 1 · Crear la base de datos en Neon

1. Entra a <https://neon.com> y crea la cuenta (puedes usar GitHub).
2. **Create project**:
   - Nombre: `farmacia-aduviri`
   - Región: la más cercana a tu público (`AWS us-east-1` o `us-west-2`).
   - Versión de PostgreSQL: la que venga por defecto (16 o 17).
3. Al terminar, abre **Connection string** y copia la cadena completa. Se ve así:

   ```
   postgresql://neondb_owner:AbC123xyz@ep-cool-name-123456-pooler.us-east-1.aws.neon.tech/neondb?sslmode=require
   ```

   Guárdala: es tu `DATABASE_URL`. **No la subas al repositorio.**

4. No hace falta crear tablas a mano: el paso 3 las crea solas.

### Paso 1 alternativo · Con el CLI de Neon

Si prefieres hacerlo desde la terminal (es lo que quedó configurado en este
repositorio):

```bash
npm i -g neon@latest
neon login                       # abre el navegador
neon init -y --org-id <org-id> --project-id <project-id> \
  --branch production --services postgres
neon deploy
```

Esto crea `neon.ts`, vincula el proyecto (carpeta `.neon/`, ignorada por git) y
escribe en `.env`:

| Variable | Uso |
|---|---|
| `DATABASE_URL` | Cadena con `-pooler`. La usa la aplicación |
| `DATABASE_URL_UNPOOLED` | Conexión directa. La usan las migraciones |

> El CLI también instala plugins y skills para agentes de IA y crea un
> `package.json` con `@neon/config`. No afecta a la app de Python: solo sirve para
> volver a ejecutar `neon deploy`.

Con los datos ya en `.env`, aplica el esquema y copia la información:

```powershell
.\.venv\Scripts\python.exe scripts\migraciones.py
.\.venv\Scripts\python.exe scripts\importar_a_postgres.py --reemplazar
```

## Paso 2 · Publicar la aplicación en Render

1. Entra a <https://render.com> y registra la cuenta con GitHub.
2. **New → Blueprint** y elige el repositorio
   `Argumento0105/farmacia_aduviri_s.a`.
3. Render detecta `render.yaml`. Cuando pregunte por la variable
   **`DATABASE_URL`**, pega la cadena de Neon del paso 1.
4. Pulsa **Apply / Create**. El primer despliegue tarda 3–5 minutos.

Si prefieres configurarlo a mano (**New → Web Service**):

| Campo | Valor |
|---|---|
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python scripts/migraciones.py && gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120 run:app` |
| Health Check Path | `/api/health` |

Variables de entorno:

```
DATABASE_URL          = <cadena de Neon con -pooler>
DATABASE_URL_UNPOOLED = <cadena de Neon sin -pooler>
SECRET_KEY            = <cadena larga y aleatoria>
SESSION_COOKIE_SECURE = 1
PYTHON_VERSION        = 3.12.8
FLASK_DEBUG           = 0
```

Toda la app consulta por `DATABASE_URL` (la del pooler), que soporta mejor la
concurrencia. `scripts/migraciones.py` cambia solo para las migraciones a
`DATABASE_URL_UNPOOLED`, porque PgBouncer en modo transacción no admite las
operaciones de sesión que necesita Alembic.

`SECRET_KEY` puedes generarla así:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

El comando de arranque ya ejecuta `scripts/migraciones.py` en cada despliegue, así que
el esquema de la base se mantiene solo.

## Paso 3 · Cargar los datos

Tienes dos caminos. Elige **uno**.

### Opción A · Datos de demostración desde cero

En el panel de Render, abre tu servicio → pestaña **Shell**:

```bash
flask --app run.py seed
flask --app run.py seed-extra
```

Crea las 6 categorías, 38 productos, usuarios, pedidos, proveedores, cupones,
reseñas, banners y sucursales.

### Opción B · Copiar exactamente lo que ya tienes en SQLite

Desde tu computadora, en la raíz del proyecto, apuntando a Neon:

```powershell
$env:DATABASE_URL = "postgresql://...neon.tech/neondb?sslmode=require"

# 1. Crear el esquema en Neon (conexión directa)
.\.venv\Scripts\python.exe scripts\migraciones.py

# 2. Copiar las 11 tablas (con --reemplazar si ya hay algo)
.\.venv\Scripts\python.exe scripts\importar_a_postgres.py --reemplazar
```

Salida esperada:

```
Origen : instance\farmacia.db
Destino: postgresql+psycopg://neondb_owner:***@ep-...neon.tech/neondb
Copiando tablas...
  - banners: 3 filas
  - branches: 3 filas
  - categories: 6 filas
  - coupons: 4 filas
  - suppliers: 8 filas
  - users: 9 filas
  - orders: 12 filas
  - products: 39 filas
  - order_items: 22 filas
  - reviews: 8 filas
  - stock_movements: 76 filas
```

El script respeta el orden de las claves foráneas y reajusta los contadores
`SERIAL` para que los nuevos registros del panel no choquen.

## Paso 4 · Verificar

Sustituye `https://farmacia-aduviri.onrender.com` por tu URL real:

| Qué probar | URL |
|---|---|
| Inicio | `/` |
| Catálogo | `/catalogo` |
| API | `/api/health` y `/api/docs` |
| Panel | `/admin/` |

Accesos de demostración:

- Admin: `admin@aduvirisa.com` / `Admin123!`
- Cliente: `cliente@demo.com` / `Demo123!`

**Cambia la contraseña del administrador** antes de entregar el proyecto.

HTTPS y las cookies seguras ya vienen activados (`SESSION_COOKIE_SECURE=1`).

---

## Limitaciones del plan gratuito

| Límite | Efecto real |
|---|---|
| Se duerme tras 15 min sin visitas | La primera visita tarda **~1 minuto** en cargar |
| Neon se suspende a los 5 min sin uso | Despierta solo en segundos, sin hacer nada |
| 750 horas de instancia al mes | Alcanza para un servicio encendido 24/7 (~730 h) |
| 512 MB de RAM | Suficiente: la app usa ~100 MB |
| Disco efímero | Irrelevante: los datos viven en Neon |

Como el disco de Render es temporal, **nunca** uses SQLite en producción: si no
existe `DATABASE_URL`, la app crea `instance/farmacia.db` y ese archivo se pierde
en cada despliegue.

### Evitar el minuto de espera

Solo si lo necesitas para una exposición:

1. Crea una cuenta gratis en <https://cron-job.org>.
2. Programa una llamada cada 10 minutos a `https://TU-SITIO/api/health`.
3. El servicio deja de dormirse.

Costo: consume horas de instancia. Con visitas normales conviene dejarlo dormir y
entrar 2 minutos antes de la demo.

---

## Actualizar el sitio

```bash
git add .
git commit -m "cambios"
git push origin main
```

Render despliega solo en cada push a `main` (si el esquema cambia, `flask db upgrade`
se ejecuta en el arranque).

## Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| `Could not parse SQLAlchemy URL` | La variable se pegó **con comillas** (`"postgresql://..."`) o con el nombre incluido. Pega solo la cadena. La app ya lo tolera desde la última versión |
| `ModuleNotFoundError: psycopg` | Falta `psycopg[binary]` en `requirements.txt` o el servicio no se reconstruyó |
| `password authentication failed` | La URL de Neon está incompleta o le falta `?sslmode=require` |
| `relation "users" does not exist` | No se ejecutó `flask db upgrade` |
| `can't subtract offset-naive...` | Fechas con zona horaria: revisa que la copia haya usado el script |
| La app se reinicia sola | Revisa **Logs** en Render: suele ser un error de migración |
| Los datos desaparecieron | Estás usando SQLite en Render; configura `DATABASE_URL` |

## Costos

| Escenario | Costo |
|---|---|
| Render Free + Neon Free | **$0 para siempre** |
| Quitar el modo dormido (Render Starter) | $7/mes |
| Base de datos sin límite de almacenamiento | Neon Scale (desde $19/mes) |

---

## Alternativa: seguir en PythonAnywhere

Si prefieres no migrar, [`DESPLIEGUE.md`](../DESPLIEGUE.md) mantiene la guía actual.
Recuerda que el plan gratuito exige pulsar **"Run until 1 month from today"** cada
mes; el plan Developer ($10/mes) lo elimina.
