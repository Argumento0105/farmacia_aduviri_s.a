# Plataforma de Comercio Electrónico para Farmacias Aduviri S.A.
## Informe del proyecto

**Carrera:** Ingeniería de Sistemas — Universidad Pública de El Alto (UPEA)  
**Gestión:** 2026  
**Tecnologías:** Python · Flask · SQLAlchemy · SQLite / PostgreSQL

---

## 1. Introducción

Este proyecto plantea el desarrollo de una plataforma web similar a un comercio electrónico, pensada específicamente para el rubro farmacéutico. Su idea central es ofrecer un espacio digital donde los clientes puedan consultar medicamentos y productos de farmacia, revisar precios y características, registrarse, iniciar sesión y realizar compras con comodidad.

El sistema se construye con Python y Flask en su esencia más directa, mostrando cómo este framework permite levantar aplicaciones web claras, ligeras y funcionales sin perder control sobre la estructura del proyecto.

Por un lado, el sistema busca acompañar al usuario cotidiano en sus consultas y compras diarias. Por el otro, brinda al dueño o administrador un panel completo para manejar el negocio desde adentro: actualizar productos, organizar categorías, controlar el inventario y mantener al día la información comercial de la farmacia.

A partir de estas dos miradas —cliente y administrador— el proyecto se organiza en módulos independientes que comparten una misma base de datos y una misma identidad visual. La tienda y el panel administrativo no son sistemas separados, sino dos caras de una misma aplicación: todo cambio registrado en el panel (un precio, una imagen, una promoción o una sucursal) se refleja de inmediato en lo que ve el cliente.

---

## 2. Objetivos

El propósito del sistema se apoya en dos ejes principales que conectan la experiencia del comprador con la gestión del negocio: el cliente que busca comprar o consultar con facilidad, y el administrador o dueño que necesita mantener el control de la farmacia.

### 2.1 Objetivo general

Desarrollar una aplicación web de comercio electrónico para Farmacias Aduviri S.A. utilizando Python y Flask, que integre la atención y compra en línea para los clientes con la gestión administrativa de productos, categorías, proveedores, inventarios y promociones, mejorando la organización comercial y la accesibilidad a la información de la farmacia.

### 2.2 Objetivos específicos

**Punto uno — Facilidad de compra y consulta para el cliente.** Brindar un entorno accesible donde el usuario pueda revisar precios y características de los medicamentos y productos disponibles, gestionar su compra y, cuando corresponda, coordinar opciones de entrega o delivery de manera clara y práctica.

**Punto dos — Gestión de mercancía y administración interna.** Facilitar el manejo diario de los productos y la mercancía mediante herramientas para administrar artículos, categorías, proveedores y ofertas, dando al administrador un control ordenado y ágil sobre el movimiento de la farmacia.

---

## 3. Planteamiento del problema

Farmacias Aduviri S.A. atiende a la población de El Alto mediante sucursales físicas. La venta presencial convive con consultas y pedidos que llegan por teléfono y mensajería, mientras la información de productos, precios y existencias se actualiza en registros manuales. Esa forma de trabajo genera tres dificultades recurrentes:

1. **Información dispersa.** El cliente no cuenta con un catálogo único y actualizado donde consultar precio, presentación, laboratorio y disponibilidad antes de acercarse a la farmacia.
2. **Stock desactualizado.** Las ventas y los ingresos de mercadería no siempre se reflejan en el mismo registro, lo que produce faltantes, ventas de productos agotados o compras innecesarias.
3. **Poca visibilidad del negocio.** El administrador no dispone de indicadores inmediatos sobre productos por vencer, stock bajo, pedidos pendientes o ingresos del mes, y depende de revisiones manuales para tomar decisiones.

El proyecto responde a esa realidad con una plataforma web que unifica el catálogo, el registro de clientes, el carrito, los pedidos y la administración interna en un solo sistema, sin exigir infraestructura costosa ni conocimientos técnicos avanzados para su operación diaria.

---

## 4. Justificación

**Justificación social.** La plataforma acerca la farmacia a personas que no pueden desplazarse con facilidad, que tienen horarios limitados o que prefieren consultar antes de comprar. La información de precios, presentaciones y stock queda disponible en todo momento, y el pedido puede coordinarse con entrega a domicilio.

**Justificación operativa.** El panel administrativo concentra en un solo lugar los productos, las categorías, los proveedores, el inventario, los pedidos, los clientes, los cupones, las reseñas, el carrusel de la página principal y las sucursales. Cada movimiento de stock queda registrado y cada venta descuenta existencias de forma automática, reduciendo errores y reprocesos.

**Justificación técnica.** Flask permite construir la aplicación con una estructura modular y comprensible, usando únicamente las piezas necesarias. La separación en *blueprints* y en carpetas por módulo facilita el mantenimiento, las pruebas y la incorporación de nuevas funciones. El uso de SQLAlchemy y migraciones versionadas permite iniciar con SQLite y pasar a PostgreSQL sin reescribir la lógica del negocio.

**Justificación académica.** El desarrollo aplica contenidos de ingeniería de software: análisis de requerimientos, diseño de bases de datos relacionales, arquitectura por capas, seguridad de aplicaciones web, pruebas automatizadas y documentación técnica.

---

## 5. Alcance del sistema

### 5.1 Incluido

- Catálogo público con búsqueda, filtros por categoría, ofertas y productos que requieren receta.
- Ficha de producto con imagen por URL, precio en bolivianos, descuento, stock, proveedor y reseñas.
- Registro, inicio de sesión y área de cuenta para clientes.
- Carrito por sesión con control de cantidades.
- Checkout con datos de entrega, referencia, notas, método de pago y cálculo de envío.
- Panel administrativo con **diez CRUD completos**: productos, categorías, proveedores, inventario, pedidos, clientes, cupones, reseñas, carrusel y sucursales.
- Carrusel administrable en la página de inicio.
- Control de stock con trazabilidad de entradas y salidas.
- API JSON documentada para consultas de productos y estadísticas.
- Migraciones de base de datos y datos de demostración reproducibles.

### 5.2 Fuera de alcance (versión actual)

- Pasarela de pago real: el método de pago se registra, pero el cobro se concreta fuera del sistema.
- Facturación fiscal y conexión con impresoras o lectores de código de barras.
- Aplicación móvil nativa.
- Seguimiento GPS del reparto en tiempo real.
- Inventario separado por sucursal: las sucursales se administran como información de contacto y atención.
- Notificaciones automáticas por correo o WhatsApp.

Estas delimitaciones permiten entregar una base sólida y funcional, dejando preparada la arquitectura para futuras ampliaciones.

---

## 6. Marco tecnológico

| Componente | Tecnología | Uso en el proyecto |
| --- | --- | --- |
| Lenguaje | Python 3.13 | Lógica del servidor, modelos, comandos y pruebas |
| Framework web | Flask | Enrutamiento, blueprints, plantillas, sesiones |
| Motor de plantillas | Jinja2 | Vistas HTML reutilizables y macros |
| ORM | SQLAlchemy / Flask-SQLAlchemy | Modelo de datos y consultas |
| Migraciones | Flask-Migrate / Alembic | Versionado del esquema |
| Autenticación | Flask-Login | Sesiones y control de acceso |
| Formularios | Flask-WTF / WTForms | Validación y protección CSRF |
| API | Flask-Ninja + Pydantic | Endpoints JSON y esquemas |
| Base de datos | SQLite (desarrollo) / PostgreSQL (producción) | Persistencia |
| Servidor | Waitress | Ejecución local sin recarga |
| Frontend | HTML5, CSS3 y JavaScript | Interfaz responsive, sin frameworks pesados |

Flask se eligió por su carácter de *microframework*: ofrece lo esencial y deja que el proyecto defina su propia organización. Esa libertad se aprovechó para separar la tienda, la cuenta del cliente, el panel administrativo y cada CRUD en módulos independientes, todos registrados como *blueprints* sobre una misma aplicación creada con el patrón *application factory*.

El frontend se desarrolló con HTML semántico, CSS propio y JavaScript sin dependencias externas. Se cuidaron la accesibilidad (etiquetas, foco visible, textos alternativos), el diseño responsive y el rendimiento, evitando bibliotecas que no aportaran valor directo.

---

## 7. Arquitectura del sistema

La aplicación sigue una organización por responsabilidades:

- **Fábrica de aplicación** (`create_app`): configura Flask, base de datos, login, CSRF, migraciones, blueprints, filtros de plantilla y manejo de errores.
- **Blueprints de tienda**: `main` (catálogo, carrito, checkout, nosotros), `auth` (registro, login, logout) y `account` (perfil e historial).
- **Blueprint administrativo**: `admin` conserva el dashboard y la guarda de acceso.
- **Paquetes CRUD**: cada módulo vive en `farmacia/cruds/<modulo>/` con `routes.py` y `forms.py`, y se registra con su propio blueprint.
- **Capa de servicios**: métricas, alertas y datos del dashboard.
- **Utilidades**: carrito, formato de moneda boliviana, slugs, etiquetas de fecha y helpers de navegación.
- **Plantillas**: vistas de tienda, autenticación, cuenta, errores y un conjunto de plantillas genéricas para listados y formularios del panel.
- **Migraciones y datos semilla**: versionado del esquema y comandos `seed` / `seed-extra`.

```
farmacia/
├─ __init__.py          # create_app, registro de blueprints
├─ models.py            # User, Category, Product, Supplier, Order…
├─ forms.py             # Formularios de autenticación y checkout
├─ services.py          # Métricas, alertas y datos del dashboard
├─ utils.py             # Carrito, formato de moneda, slugs
├─ api.py               # API Flask-Ninja + esquemas Pydantic
├─ cli.py               # Comandos seed y seed-extra
├─ blueprints/
│  ├─ main.py           # Tienda, catálogo, carrito y checkout
│  ├─ auth.py           # Login, registro y logout
│  ├─ account.py        # Cuenta de cliente y pedidos
│  └─ admin.py          # Dashboard + guarda de acceso
├─ cruds/
│  ├─ common.py         # Guarda, paginación y filtros compartidos
│  ├─ crudproductos/
│  ├─ crudcategorias/
│  ├─ crudproveedores/
│  ├─ crudinventario/
│  ├─ crudpedidos/
│  ├─ crudclientes/
│  ├─ crudcupones/
│  ├─ crudresenas/
│  ├─ crudbanners/
│  └─ crudsucursales/
├─ templates/           # main, auth, account, admin, errors
└─ static/
   ├─ css/              # base.css, store.css, admin.css
   ├─ js/               # store.js, admin.js
   └─ img/              # favicon.svg
```

Esta estructura permite que un módulo nuevo se agregue creando su carpeta, sus rutas y su formulario, sin tocar la lógica de los demás. Las plantillas genéricas de listado y formulario reducen la duplicación y mantienen una experiencia coherente en todo el panel.

---

## 8. Modelo de datos

El esquema relacional está compuesto por las siguientes entidades:

| Entidad | Propósito | Datos principales |
| --- | --- | --- |
| `User` | Clientes y administradores | Nombre, correo, teléfono, dirección, rol, estado, contraseña cifrada |
| `Category` | Clasificación del catálogo | Nombre, slug, ícono, descripción, orden, estado |
| `Product` | Artículos de la farmacia | SKU, nombre, categoría, proveedor, imagen URL, laboratorio, presentación, precios, stock, stock mínimo, vencimiento, receta, destacado |
| `Supplier` | Proveedores | Nombre, contacto, teléfono, correo, dirección, notas |
| `Order` | Pedidos | Código, cliente, estado, subtotal, envío, total, pago, entrega, notas |
| `OrderItem` | Líneas del pedido | Pedido, producto, cantidad, precio unitario, subtotal |
| `StockMovement` | Trazabilidad de inventario | Producto, cambio de cantidad, tipo, motivo, nota, fecha |
| `Coupon` | Promociones | Código, tipo de descuento, valor, compra mínima, vigencia, usos |
| `Review` | Reseñas de productos | Producto, autor, calificación, comentario, visibilidad |
| `Banner` | Diapositivas del carrusel | Título, subtítulo, imagen URL, enlace, texto del botón, orden, estado |
| `Branch` | Sucursales | Nombre, dirección, teléfono, horario, encargado, notas |

Las relaciones principales son: una categoría agrupa muchos productos; un proveedor abastece muchos productos; un pedido pertenece a un cliente y contiene varias líneas; cada línea referencia un producto; cada movimiento de stock pertenece a un producto; cada reseña pertenece a un producto; y cada banner o sucursal se administra de forma independiente.

Reglas de negocio asociadas al modelo:

- El stock se descuenta al confirmar un pedido y se devuelve al cancelarlo o eliminarlo.
- Al editar un pedido, el stock se recalcula por diferencia entre las cantidades anteriores y las nuevas.
- Las eliminaciones que romperían el historial se bloquean con mensajes claros: un producto con pedidos, una categoría o proveedor con productos, o una cuenta con pedidos no se pueden borrar.
- Un administrador no puede desactivar su propia cuenta.
- Los precios se almacenan con precisión decimal y se muestran en bolivianos con el formato `Bs. 1.250,50`.

---

## 9. Módulos del sistema

### 9.1 Tienda en línea

- **Inicio.** Presenta el carrusel administrable, las categorías, los productos destacados, las ofertas y los accesos a las secciones principales.
- **Catálogo.** Permite buscar por nombre o principio activo, filtrar por categoría, ver solo ofertas o solo productos con receta, y navegar con paginación.
- **Ficha de producto.** Muestra imagen, precio, descuento, presentación, laboratorio, proveedor, disponibilidad, indicaciones y reseñas visibles de clientes.
- **Carrito.** Se guarda en la sesión, permite modificar cantidades y eliminar ítems, y muestra el resumen con subtotal y envío estimado.
- **Checkout.** Solicita datos de entrega (ciudad, dirección, referencia, teléfono), notas y método de pago (efectivo, QR o tarjeta). El envío cuesta Bs. 10 y es gratis desde Bs. 150 de subtotal.
- **Cuenta de cliente.** Permite editar el perfil, consultar el historial de pedidos y ver el detalle de cada uno.
- **Nosotros.** Reúne la información institucional y las sucursales activas con dirección, horario y teléfono.

### 9.2 Panel administrativo

El panel está protegido por rol de administrador y se organiza en diez módulos, cada uno en su propia carpeta:

| # | Módulo | Carpeta | Ruta | Función principal |
| --- | --- | --- | --- | --- |
| 1 | Productos | `crudproductos` | `/admin/productos` | Alta, edición, imagen URL, precios y stock |
| 2 | Categorías | `crudcategorias` | `/admin/categorias` | Organización del catálogo |
| 3 | Proveedores | `crudproveedores` | `/admin/proveedores` | Datos de abastecimiento |
| 4 | Inventario | `crudinventario` | `/admin/inventario` | Entradas, salidas y trazabilidad |
| 5 | Pedidos | `crudpedidos` | `/admin/pedidos` | Creación manual, estados y stock |
| 6 | Clientes | `crudclientes` | `/admin/usuarios` | Cuentas, roles y estado |
| 7 | Cupones | `crudcupones` | `/admin/cupones` | Descuentos y vigencias |
| 8 | Reseñas | `crudresenas` | `/admin/resenas` | Moderación de opiniones |
| 9 | Carrusel | `crudbanners` | `/admin/carrusel` | Diapositivas del inicio |
| 10 | Sucursales | `crudsucursales` | `/admin/sucursales` | Puntos de atención |

Cada módulo ofrece listado con búsqueda, filtros, paginación, creación, edición y eliminación. El **dashboard** complementa la gestión con ingresos del mes, pedidos registrados, productos activos, clientes, gráfico de movimientos de inventario y alertas de stock bajo o productos por vencer.

### 9.3 Funcionalidades transversales

**Carrusel de la farmacia.** Se administra como cualquier otro módulo. Admite título, subtítulo, imagen por URL, enlace, texto del botón, orden y estado. En el inicio funciona con reproducción automática, flechas, puntos de navegación, gesto de deslizamiento en móviles y pausa al pasar el mouse o cambiar de pestaña. Si no hay banners activos, se muestra el *hero* clásico como respaldo.

**Imagen de producto por URL.** El formulario de productos incluye un campo para pegar la dirección de una imagen y una vista previa en vivo. La imagen se usa en las tarjetas del catálogo, en la ficha del producto y en las miniaturas del panel; si la URL falla, se muestra el ícono de la categoría como alternativa.

**Gestión de stock.** Toda entrada o salida queda registrada como movimiento con motivo y nota. El stock del producto se actualiza en la misma operación y los pedidos ajustan existencias de forma automática.

**API JSON.** La aplicación expone endpoints de consulta de productos y estadísticas, con documentación interactiva en `/api/docs`, útil para integraciones futuras o para el consumo desde otros clientes.

---

## 10. Metodología de desarrollo

El trabajo se organizó en fases iterativas:

1. **Relevamiento y análisis.** Identificación de las necesidades de la farmacia, definición de actores (cliente y administrador) y listado de requerimientos funcionales y no funcionales.
2. **Diseño.** Modelo entidad-relación, definición de módulos, bosquejo de la navegación y del panel, y elección de la paleta y los componentes visuales.
3. **Implementación.** Construcción incremental de la tienda, la autenticación, la cuenta y los diez CRUD, con migraciones versionadas en cada cambio de esquema.
4. **Pruebas.** Pruebas de integración automatizadas, verificación manual de rutas, revisión visual y validación de los archivos JavaScript.
5. **Documentación y puesta en marcha.** README, scripts de instalación, datos de demostración y servidor local con Waitress.

Se adoptaron convenciones para mantener el código predecible: nombres de módulos y rutas en español, un blueprint por CRUD, plantillas genéricas compartidas, formularios WTForms por módulo, migraciones de Alembic y un comando de datos complementarios idempotente (`seed-extra`) que puede ejecutarse varias veces sin duplicar registros.

---

## 11. Pruebas y resultados

Las pruebas se ejecutan con `unittest` sobre una base SQLite en memoria, de modo que no alteran los datos de demostración. La suite cubre:

| Grupo | Qué verifica |
| --- | --- |
| Páginas públicas | Inicio, catálogo, producto, carrito y nosotros responden correctamente |
| Autenticación | Registro, login, logout y acceso restringido al panel |
| Los diez CRUD | Listados y formularios de los diez módulos responden y permiten crear registros |
| Productos | Creación con imagen URL, proveedor, precio, stock y vencimiento |
| Proveedores y cupones | Alta, validación y etiqueta de descuento |
| Carrusel y sucursales | Alta de banner y sucursal, y aparición del carrusel en el inicio |
| Reseñas | Calificación, visibilidad y actualización del promedio del producto |
| Inventario | Movimiento de entrada y actualización del stock |
| Clientes | Alta de cuenta con contraseña cifrada |
| Pedidos | Creación manual con líneas, cálculo de totales y descuento de stock |
| Eliminaciones | Borrado de categoría vacía y bloqueo de borrados que rompen historial |
| API y errores | Endpoints JSON, protección por sesión y página 404 |

**Resultados obtenidos:**

- **21 pruebas de integración aprobadas** sin fallos.
- Verificación de más de treinta rutas reales (tienda, panel, listados, formularios, detalle y edición de pedidos) con respuesta correcta.
- Instalación limpia comprobada: migraciones, carga de datos y datos complementarios sobre una base vacía, con la versión de esquema esperada.
- Revisión visual del inicio, el catálogo, la ficha de producto, el dashboard, los listados y los formularios, sin errores de consola.
- Validación sintáctica de los archivos JavaScript y compilación correcta de todo el código Python.

---

## 12. Seguridad y buenas prácticas

- **Contraseñas cifradas** con el algoritmo de hash de Werkzeug; nunca se almacenan en texto plano.
- **Protección CSRF** en todos los formularios mediante Flask-WTF.
- **Sesiones** gestionadas por Flask-Login, con cierre de sesión explícito y redirección de usuarios no autenticados.
- **Control de roles:** solo las cuentas con rol `admin` acceden al panel; las rutas administrativas usan una guarda común.
- **Validación de entrada** en el servidor con WTForms y verificaciones adicionales en las rutas.
- **Consultas parametrizadas** a través del ORM, que evita la concatenación de SQL.
- **Reglas de integridad:** claves foráneas, bloqueo de eliminaciones que romperían el historial y protección de la propia cuenta del administrador.
- **Configuración por variables de entorno** (`.env`), con clave secreta y URL de base de datos fuera del código.
- **Migraciones versionadas** para aplicar cambios de esquema de forma controlada y reversible.

---

## 13. Instalación y uso

**Requisitos:** Python 3.12 o superior y conexión a Internet para instalar dependencias.

Instalación guiada en Windows:

```powershell
.\instalar.bat
```

El script crea el entorno virtual, instala las dependencias, aplica las migraciones, carga los datos de demostración y completa proveedores, cupones, reseñas, banners y sucursales.

Para iniciar la tienda:

```powershell
.\iniciar.bat
```

También es posible ejecutar manualmente:

```powershell
.\.venv\Scripts\python.exe -m flask --app run.py db upgrade
.\.venv\Scripts\python.exe -m flask --app run.py seed
.\.venv\Scripts\python.exe -m flask --app run.py seed-extra
.\.venv\Scripts\python.exe app.py
```

La aplicación queda disponible en `http://127.0.0.1:5000`.

**Cuentas de demostración:**

- Administrador: `admin@aduvirisa.com` / `Admin123!`
- Cliente: `cliente@demo.com` / `Demo123!`

Los datos de ejemplo incluyen 6 categorías, 38 productos, 8 cuentas, 11 pedidos, 8 proveedores, 4 cupones, 8 reseñas, 3 banners y 3 sucursales.

---

## 14. Conclusiones

El sistema cumple con el objetivo general planteado: integra en una sola plataforma la experiencia de compra del cliente y la gestión administrativa de la farmacia, con una interfaz en español, precios en bolivianos y un diseño adaptable a distintos tamaños de pantalla.

La separación en diez CRUD independientes, cada uno en su propia carpeta y con su propio blueprint, demostró ser una decisión acertada: el código es más fácil de leer, de probar y de ampliar. Las plantillas genéricas reducen la duplicación y mantienen la coherencia visual, mientras que los formularios y validaciones específicos conservan las reglas de cada módulo.

El control de stock, la trazabilidad de movimientos y las protecciones de borrado aportan confiabilidad operativa. El carrusel administrable y las imágenes por URL permiten mantener la vidriera digital actualizada sin intervención técnica, y los cupones, reseñas y sucursales completan una presencia comercial coherente.

Desde el punto de vista académico, el proyecto permitió aplicar de forma conjunta diseño de bases de datos, arquitectura web, seguridad, pruebas automatizadas y documentación. Flask, lejos de resultar limitante, facilitó construir una aplicación ordenada y comprensible, con la posibilidad de migrar a PostgreSQL y desplegarse en un servidor real cuando el negocio lo requiera.

---

## 15. Recomendaciones y trabajo futuro

- Integrar una pasarela de pago para confirmar cobros con QR y tarjeta en línea.
- Incorporar facturación y reportes exportables en PDF o Excel.
- Enviar notificaciones automáticas de pedido por correo o WhatsApp.
- Separar el inventario por sucursal y permitir transferencias entre puntos de venta.
- Desarrollar una aplicación móvil o una interfaz PWA para pedidos rápidos.
- Agregar seguimiento del reparto y confirmación de entrega.
- Ampliar la suite con pruebas de extremo a extremo y pruebas de carga.
- Implementar respaldos automáticos de la base de datos y monitoreo del servidor.
- Desplegar en un servicio en la nube con HTTPS y dominio propio.

---

## Bibliografía

- Documentación oficial de Flask. https://flask.palletsprojects.com/
- Documentación oficial de SQLAlchemy. https://docs.sqlalchemy.org/
- Documentación oficial de Flask-SQLAlchemy. https://flask-sqlalchemy.palletsprojects.com/
- Documentación oficial de Alembic y Flask-Migrate. https://alembic.sqlalchemy.org/
- Documentación oficial de Flask-Login. https://flask-login.readthedocs.io/
- Documentación oficial de WTForms y Flask-WTF. https://wtforms.readthedocs.io/
- Documentación oficial de Flask-Ninja. https://flask-ninja.readthedocs.io/
- MDN Web Docs: HTML, CSS y JavaScript. https://developer.mozilla.org/
- Documentación de Waitress. https://docs.pylonsproject.org/projects/waitress/

---

## Anexos

### Anexo A. Cuentas de demostración

| Rol | Correo | Contraseña |
| --- | --- | --- |
| Administrador | `admin@aduvirisa.com` | `Admin123!` |
| Cliente | `cliente@demo.com` | `Demo123!` |

### Anexo B. Comandos útiles

| Acción | Comando |
| --- | --- |
| Instalar todo | `instalar.bat` |
| Iniciar la tienda | `iniciar.bat` |
| Aplicar migraciones | `flask --app run.py db upgrade` |
| Cargar datos demo | `flask --app run.py seed` |
| Cargar datos complementarios | `flask --app run.py seed-extra` |
| Ejecutar pruebas | `python -m unittest discover -s tests` |
| Servidor de producción local | `python serve.py` |

### Anexo C. Resumen de datos de demostración

| Registro | Cantidad |
| --- | --- |
| Categorías | 6 |
| Productos | 38 |
| Cuentas | 8 |
| Pedidos | 11 |
| Proveedores | 8 |
| Cupones | 4 |
| Reseñas | 8 |
| Banners de carrusel | 3 |
| Sucursales | 3 |
