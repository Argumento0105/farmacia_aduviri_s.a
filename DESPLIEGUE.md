# Despliegue en internet con PythonAnywhere

Esta guía publica **Farmacias Aduviri S.A.** en una URL pública del tipo
`https://TU_USUARIO.pythonanywhere.com`, sin costo y sin tarjeta de crédito.
La aplicación conserva su base de datos SQLite (`instance/farmacia.db`) y sus
datos de demostración.

> **Tiempo estimado:** 15–20 minutos.
> **Requisito:** una cuenta gratuita de PythonAnywhere. No se puede crear la
> cuenta de forma automática: el registro lo debes hacer tú (correo y
> contraseña). El resto de los pasos está automatizado.

---

## 1. Crear la cuenta

1. Entra a <https://www.pythonanywhere.com/registration/register/beginner/>.
2. Elige el plan **Free** (Beginner) y completa el registro.
3. Confirma el correo si te lo solicita.
4. Anota tu **nombre de usuario**: será parte de la URL final.

---

## 2. Publicar el código (automático)

> **Importante:** estos comandos se ejecutan en la **consola Bash de
> PythonAnywhere** (en el navegador), no en PowerShell, CMD ni Git Bash de tu
> PC. Sabrás que estás en el lugar correcto porque el prompt se ve así:
> `DEXTER507@pythonanywhere:~$`.

En el panel de PythonAnywhere abre **Consoles → Bash** y pega estos dos comandos:

```bash
git clone https://github.com/Argumento0105/farmacia_aduviri_s.a.git ~/farmacia_aduviri_s.a
bash ~/farmacia_aduviri_s.a/deploy/pythonanywhere.sh
```

El segundo comando:

- crea el entorno virtual `~/.virtualenvs/farmacia-venv`;
- instala las dependencias de `requirements.txt`;
- genera un `.env` privado con una `SECRET_KEY` aleatoria;
- aplica las migraciones (`flask db upgrade`);
- carga los datos de demostración (`flask seed`) solo si la base está vacía.

Si el repositorio ya estaba clonado, basta con volver a ejecutar el script:
actualiza el código, las dependencias y la base de datos.

> **¿El repositorio es privado?** En este proyecto es público, pero si algún día
> lo cambias, clónalo con un token de GitHub:
> `git clone https://TOKEN@github.com/USUARIO/REPO.git ~/farmacia_aduviri_s.a`.

---

## 3. Crear la aplicación web

1. Ve a la pestaña **Web** y pulsa **Add a new web app**.
2. Acepta el dominio `TU_USUARIO.pythonanywhere.com`.
3. Elige **Manual configuration** (no elijas "Flask": necesitamos controlar el
   archivo WSGI y el entorno virtual).
4. Selecciona la versión de Python más reciente disponible
   (**3.13** o, si no aparece, **3.12**). Debe ser 3.10 o superior.

### 3.1. Código y entorno

En la misma página **Web**, completa la sección **Code**:

| Campo | Valor |
| --- | --- |
| **Source code** | `/home/TU_USUARIO/farmacia_aduviri_s.a` |
| **Working directory** | `/home/TU_USUARIO/farmacia_aduviri_s.a` |

En la sección **Virtualenv**:

| Campo | Valor |
| --- | --- |
| **Virtualenv** | `/home/TU_USUARIO/.virtualenvs/farmacia-venv` |

### 3.2. Archivo WSGI

Pulsa el enlace **WSGI configuration file** (abre
`/var/www/TU_USUARIO_pythonanywhere_com_wsgi.py`), borra todo el contenido y
pega esto:

```python
import glob
import os
import sys

PROJECT_DIR = os.path.expanduser("~/farmacia_aduviri_s.a")
VENV_DIR = os.path.expanduser("~/.virtualenvs/farmacia-venv")

paths = [PROJECT_DIR]
paths += glob.glob(os.path.join(VENV_DIR, "lib", "python*", "site-packages"))
paths += glob.glob(os.path.join(VENV_DIR, "lib64", "python*", "site-packages"))

for path in paths:
    if path not in sys.path:
        sys.path.insert(0, path)

os.chdir(PROJECT_DIR)

from dotenv import load_dotenv

load_dotenv(os.path.join(PROJECT_DIR, ".env"))

from farmacia import create_app

application = create_app()
```

> Este WSGI agrega también el `site-packages` del entorno virtual. Es la
> solución cuando PythonAnywhere muestra
> `ModuleNotFoundError: No module named 'flask_ninja'` aunque el virtualenv
> esté configurado en la pestaña Web.

Guarda el archivo. (El mismo contenido está en
`deploy/pythonanywhere_wsgi.py`.)

### 3.3. Archivos estáticos

En la sección **Static files** agrega una fila:

| URL | Directory |
| --- | --- |
| `/static/` | `/home/TU_USUARIO/farmacia_aduviri_s.a/farmacia/static/` |

Esto permite que PythonAnywhere sirva CSS, JavaScript e imágenes sin consumir
tiempo de CPU de la aplicación.

### 3.4. Forzar HTTPS

En la sección **Security** de la pestaña **Web**, activa **Force HTTPS**. El
`.env` generado por el script ya configura la cookie de sesión como `Secure`,
así que la aplicación debe abrirse siempre por `https://`.

### 3.5. Recargar

Pulsa el botón verde **Reload** y abre:

```
https://TU_USUARIO.pythonanywhere.com
```

---

## 4. Verificación rápida

| Página | URL |
| --- | --- |
| Inicio | `/` |
| Catálogo | `/catalogo` |
| Ficha de producto | `/producto/paracetamol-500-mg` |
| Carrito | `/carrito` |
| Inicio de sesión | `/login` |
| Panel administrativo | `/admin/` |
| Documentación de la API | `/api/docs` |
| Estado del servicio | `/api/health` |

Cuentas de demostración creadas por `flask seed`:

| Rol | Correo | Contraseña |
| --- | --- | --- |
| Administrador | `admin@aduvirisa.com` | `Admin123!` |
| Cliente | `cliente@demo.com` | `Demo123!` |

---

## 5. Seguridad mínima antes de compartir la URL

La URL será pública y las cuentas de demostración también, así que:

1. **Cambia la contraseña del administrador.** En la consola Bash:

   ```bash
   cd ~/farmacia_aduviri_s.a
   source ~/.virtualenvs/farmacia-venv/bin/activate
   flask --app run.py shell
   ```

   Dentro de la consola de Flask:

   ```python
   from farmacia.extensions import db
   from farmacia.models import User

   admin = db.session.scalar(db.select(User).where(User.email == "admin@aduvirisa.com"))
   admin.set_password("UnaClaveLargaYUnica2026!")
   db.session.commit()
   exit()
   ```

2. **No subas el archivo `.env`** al repositorio. Ya está en `.gitignore` y el
   script genera uno nuevo en el servidor.
3. **No publiques la base `instance/farmacia.db`**; también está ignorada por Git.
4. Si vas a usar la tienda con datos reales, desactiva o elimina los usuarios y
   pedidos de demostración, y considera migrar a PostgreSQL (ver anexo B).

---

## 6. Actualizar la versión publicada

Cada vez que subas cambios a GitHub:

```bash
bash ~/farmacia_aduviri_s.a/deploy/pythonanywhere.sh
```

Después pulsa **Reload** en la pestaña **Web**. El script conserva el `.env` y la
base de datos existentes.

---

## 7. Problemas frecuentes

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| Página 502 o "Something went wrong" | Error al importar la app | Revisa el **Error log** en la pestaña Web; casi siempre es una ruta mal escrita en el WSGI o una dependencia faltante. |
| `ModuleNotFoundError: No module named 'farmacia'` | `PROJECT_DIR` incorrecto | Verifica la ruta en el WSGI y que `Source code` apunte a la carpeta que contiene `farmacia/`. |
| `ModuleNotFoundError: No module named 'flask'` | Virtualenv no configurado | Revisa la ruta `/home/TU_USUARIO/.virtualenvs/farmacia-venv` en la pestaña Web. |
| La página carga sin estilos | Falta el mapeo de `/static/` | Agrega la fila de la sección 3.3 y recarga. |
| `no such table: users` | No se ejecutaron las migraciones | Ejecuta `flask db upgrade` y luego `flask seed` con el entorno activado. |
| `database is locked` | Demasiadas escrituras simultáneas en SQLite | Es normal en el plan gratuito con poco tráfico; para producción usa PostgreSQL. |
| Los cambios no aparecen | La web no se recargó | Pulsa **Reload**; el código nuevo no se aplica solo. |
| Las imágenes de Unsplash no cargan | Bloqueo del navegador o de la red | Son imágenes externas; verifica tu conexión. El servidor no las descarga. |

Para ver errores en vivo:

```bash
tail -f /var/log/TU_USUARIO.pythonanywhere.com.error.log
```

---

## 8. Límites del plan gratuito

- Una sola aplicación web y un dominio `*.pythonanywhere.com` (sin dominio propio).
- La aplicación puede tardar unos segundos en responder tras un periodo de
  inactividad.
- 512 MB de disco y CPU limitada; suficiente para un proyecto académico.
- No hay tareas programadas ilimitadas ni acceso SSH completo.
- HTTPS incluido.

Si el proyecto pasa a producción real, las mejoras naturales son: PostgreSQL,
almacenamiento de imágenes en un servicio externo, un dominio propio y un plan
pago con más CPU.

---

## Anexo A: despliegue manual (sin el script)

```bash
# 1. Código
git clone https://github.com/Argumento0105/farmacia_aduviri_s.a.git ~/farmacia_aduviri_s.a
cd ~/farmacia_aduviri_s.a

# 2. Entorno virtual
mkvirtualenv --python=/usr/bin/python3.13 farmacia-venv
pip install -r requirements.txt

# 3. Variables de entorno
python -c "import secrets; print(secrets.token_hex(32))"
nano .env
# SECRET_KEY=<la clave generada>
# FLASK_APP=run.py
# FLASK_DEBUG=0
# SESSION_COOKIE_SECURE=1

# 4. Base de datos
flask db upgrade
flask seed
```

Luego sigue las secciones 3 y 4 de esta guía.

---

## Anexo B: usar PostgreSQL (opcional)

PythonAnywhere ofrece PostgreSQL en todos los planes. Para usarlo:

1. Crea la base desde la pestaña **Databases** y anota usuario, contraseña,
   host y nombre.
2. Instala el driver en el entorno virtual:

   ```bash
   pip install "psycopg[binary]"
   ```

3. Agrega la URL al `.env`:

   ```env
   DATABASE_URL=postgresql+psycopg://USUARIO:CLAVE@HOST/DB
   ```

4. Vuelve a ejecutar las migraciones y la carga inicial:

   ```bash
   flask db upgrade
   flask seed
   ```

5. Recarga la aplicación.

---

## Anexo C: publicar sin GitHub (alternativa)

Si prefieres no usar Git, comprime el proyecto sin `.venv`, `instance` ni
`__pycache__`, súbelo desde la pestaña **Files** y descomprímelo en
`/home/TU_USUARIO/farmacia_aduviri_s.a`. Después ejecuta desde la consola:

```bash
cd ~/farmacia_aduviri_s.a
python3.13 -m venv ~/.virtualenvs/farmacia-venv
source ~/.virtualenvs/farmacia-venv/bin/activate
pip install -r requirements.txt
flask db upgrade
flask seed
```

Y continúa con la sección 3.
