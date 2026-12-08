# Guion de exposición · 10 minutos
## Farmacias Aduviri S.A. — Tienda en línea y panel administrativo

**Duración:** 10 minutos  
**Modalidad:** exposición individual con demostración en vivo  
**Sitio publicado:** <https://dexter507.pythonanywhere.com>  
**Panel:** <https://dexter507.pythonanywhere.com/admin/>

---

## Antes de empezar (checklist)

- [ ] Abrir la tienda en un navegador con la sesión del **cliente demo**.
- [ ] Abrir el panel en **otro navegador o en una ventana de incógnito** con la sesión del **administrador**.
- [ ] Tener abierta la imagen del diagrama: `docs/img/modelo-er.png`.
- [ ] Tener a mano las capturas de `docs/capturas/` por si falla el internet.
- [ ] Cerrar notificaciones, correo y pestañas que no se usarán.
- [ ] Probar el proyector y el audio.
- [ ] No mostrar contraseñas en pantalla.
- [ ] Ensayar la demo al menos dos veces con cronómetro.

---

## Estructura y tiempos

| Hora | Sección | Tiempo |
|---|---|---|
| 0:00 – 0:40 | Apertura y presentación | 40 s |
| 0:40 – 1:40 | Problema y justificación | 1:00 |
| 1:40 – 2:20 | Objetivo general y específicos | 40 s |
| 2:20 – 3:20 | Tecnologías y arquitectura | 1:00 |
| 3:20 – 5:00 | Demostración de la tienda | 1:40 |
| 5:00 – 6:40 | Demostración del panel administrativo | 1:40 |
| 6:40 – 7:40 | Modelo de base de datos | 1:00 |
| 7:40 – 8:40 | Pruebas, seguridad y despliegue | 1:00 |
| 8:40 – 9:20 | Uso de herramientas de IA | 40 s |
| 9:20 – 10:00 | Conclusiones, aprendizajes y cierre | 40 s |

---

## Diapositivas sugeridas

1. Portada: título, nombre, carrera, universidad.
2. Problema y justificación.
3. Objetivo general y objetivos específicos.
4. Tecnologías y arquitectura.
5. Tienda en línea (captura o demo).
6. Panel administrativo (captura o demo).
7. Modelo entidad-relación.
8. Pruebas, seguridad y despliegue.
9. Uso de herramientas de IA.
10. Conclusiones y trabajo futuro.

---

## Guion palabra por palabra

### 1. Apertura (0:00 – 0:40)

> Buenos días, profesores y compañeros. Mi nombre es **[tu nombre]** y hoy les presento **Farmacias Aduviri S.A.**, una tienda en línea con panel administrativo para una farmacia de la ciudad de El Alto.
>
> En los próximos diez minutos les mostraré qué problema resuelve, cómo está construida, una demostración real del sistema funcionando y las conclusiones del proyecto.

**Cue:** mostrar la diapositiva de portada.

---

### 2. Problema y justificación (0:40 – 1:40)

> En una farmacia de barrio, gran parte del trabajo sigue siendo manual: el cliente llama o va en persona, consulta si hay stock, el pedido se anota y el inventario se controla en cuadernos o planillas.
>
> Eso genera filas, errores de stock, pedidos perdidos y poca visibilidad del negocio. Además, las soluciones comerciales suelen tener costos mensuales que una farmacia pequeña no puede asumir.
>
> Por eso el proyecto plantea una alternativa accesible: una tienda web que funcione desde el celular, con catálogo actualizado, carrito, checkout y un panel para administrar productos, pedidos e inventario en un solo lugar.

**Cue:** diapositiva del problema.

---

### 3. Objetivo general y específicos (1:40 – 2:20)

> El objetivo general fue **desarrollar un sistema web de comercio electrónico para Farmacias Aduviri S.A.** que digitalice la venta y la gestión de inventario.
>
> Los objetivos específicos fueron:
>
> Primero, construir una tienda con catálogo, búsqueda, filtros, carrito y checkout.
>
> Segundo, implementar un panel administrativo con diez módulos de gestión.
>
> Tercero, modelar la base de datos y las relaciones entre productos, pedidos, usuarios e inventario.
>
> Cuarto, aplicar autenticación por roles, validaciones y medidas de seguridad.
>
> Y quinto, desplegar el sistema en internet y verificarlo con pruebas automatizadas.

**Cue:** diapositiva de objetivos.

---

### 4. Tecnologías y arquitectura (2:20 – 3:20)

> La solución es una aplicación web en **Python con Flask**. Usé una arquitectura organizada por *blueprints*: tienda, autenticación, cuenta de cliente, administración y diez paquetes independientes para los CRUD.
>
> La base de datos se maneja con **SQLAlchemy** y las migraciones con **Alembic**. Los formularios usan **Flask-WTF** con protección CSRF; la sesión y los roles, **Flask-Login**. La interfaz está hecha con **Jinja2, CSS y JavaScript propios**, sin frameworks pesados, para que cargue rápido en celulares de gama baja.
>
> La API está documentada con **Flask-Ninja** y OpenAPI. En desarrollo usé **SQLite**, y el sistema queda preparado para **PostgreSQL** cambiando una variable de entorno.
>
> Todo está desplegado en **PythonAnywhere**, con HTTPS.

**Cue:** diapositiva de arquitectura.

---

### 5. Demostración de la tienda (3:20 – 5:00)

> Voy a mostrar la aplicación real, no una maqueta.

**Cue:** abrir <https://dexter507.pythonanywhere.com>.

> Esta es la página de inicio: carrusel de promociones, categorías, productos destacados y ofertas.

**Cue:** bajar lentamente y mostrar las secciones.

> El catálogo permite buscar por nombre o laboratorio, filtrar por categoría, ofertas y receta, y ordenar por precio.

**Cue:** abrir **Catálogo**, escribir una búsqueda y aplicar un filtro.

> En la ficha del producto vemos precio, stock, presentación, laboratorio y reseñas.

**Cue:** abrir un producto, por ejemplo **Paracetamol 500 mg**.

> Agrego el producto al carrito.

**Cue:** pulsar **Agregar al carrito**.

> El carrito calcula el subtotal y el envío: el envío es de **10 bolivianos** y es gratis desde **150**.

**Cue:** abrir el carrito.

> Para confirmar el pedido, el cliente inicia sesión. El checkout pide dirección, teléfono, método de pago y confirmación de receta cuando corresponde.

**Cue:** abrir **Checkout** sin completar la compra, para no generar pedidos reales.

> Al confirmar, se genera un código de pedido como **ADV-2026-1042** y el stock se descuenta automáticamente.

---

### 6. Demostración del panel administrativo (5:00 – 6:40)

> Ahora el panel administrativo.

**Cue:** cambiar al navegador con la sesión de administrador y abrir `/admin/`.

> El dashboard muestra productos, stock total, stock bajo, pedidos del mes, ingresos y alertas.

**Cue:** señalar las tarjetas del dashboard.

> En **Productos** puedo crear, editar, activar o desactivar artículos. El formulario valida SKU único, precio, stock y permite previsualizar la imagen.

**Cue:** abrir **Productos → Nuevo producto** y completar un producto de prueba. Si el tiempo aprieta, solo mostrar el formulario ya lleno y guardar.

> Registro un producto de prueba… y aparece en el listado y en la tienda.

**Cue:** guardar y mostrar el mensaje de éxito.

> En **Pedidos** puedo ver el detalle, cambiar el estado y generar pedidos manuales para clientes que llaman por teléfono.

**Cue:** abrir **Pedidos** y el detalle de un pedido.

> En **Inventario** registro entradas y salidas; cada movimiento queda auditado y actualiza el stock.

**Cue:** abrir **Inventario**.

> También administro el carrusel de la portada, las sucursales, cupones, reseñas, proveedores y clientes. Son **diez módulos de gestión** en total.

**Cue:** mostrar brevemente **Carrusel** y **Sucursales**.

---

### 7. Modelo de base de datos (6:40 – 7:40)

> El modelo tiene **once tablas**. Las relaciones principales son:
>
> Una categoría tiene muchos productos; un proveedor puede tener muchos productos; un usuario tiene muchos pedidos; un pedido tiene muchos ítems; y cada producto tiene movimientos de inventario y reseñas.
>
> Las tablas de cupones, banners y sucursales se administran de forma independiente.

**Cue:** mostrar `docs/img/modelo-er.png`.

> Este es el diagrama entidad-relación. Un detalle importante: los ítems del pedido guardan una copia del nombre y del precio del producto, para conservar el histórico aunque el producto cambie después.

---

### 8. Pruebas, seguridad y despliegue (7:40 – 8:40)

> El proyecto incluye **21 pruebas de integración** con `unittest`, que cubren páginas públicas, inicio de sesión, permisos, carrito, checkout y operaciones del panel.
>
> En seguridad: contraseñas con *hash*, protección CSRF en todos los formularios, cookies `HttpOnly` y `SameSite`, cookie `Secure` en producción, control de acceso por rol y consultas parametrizadas mediante el ORM.
>
> El despliegue está en **PythonAnywhere**, con HTTPS y una base SQLite persistente. La URL es **dexter507.pythonanywhere.com**.

**Cue:** diapositiva de pruebas y seguridad; opcionalmente abrir `/api/docs`.

---

### 9. Uso de herramientas de IA (8:40 – 9:20)

> Durante el desarrollo usé herramientas de IA generativa como copiloto: para interpretar errores, proponer pruebas, revisar código y redactar documentación.
>
> Un ejemplo concreto: al desplegar apareció un error de importación de Flask-Ninja. La IA me ayudó a diagnosticar que el entorno virtual no se estaba cargando y a corregir el archivo WSGI.
>
> La IA aceleró el trabajo, pero cada sugerencia se verificó con pruebas y con la aplicación en ejecución. Las decisiones de diseño, el modelo de datos y la validación funcional fueron míos.

**Cue:** diapositiva de IA.

---

### 10. Conclusiones, aprendizajes y cierre (9:20 – 10:00)

> Como conclusión, el sistema cumple el objetivo: digitaliza catálogo, carrito, checkout, pedidos e inventario en una sola aplicación, con una experiencia usable desde el celular y un panel completo para la farmacia.
>
> Aprendí a integrar Flask, base de datos, autenticación, pruebas y despliegue real. Los principales retos fueron la seguridad de las sesiones y la puesta en producción.
>
> Como trabajo futuro: integrar pagos reales, notificaciones por correo o WhatsApp, carga de recetas, PostgreSQL y seguimiento de entregas en tiempo real.
>
> Muchas gracias. Quedo atento a sus preguntas.

**Cue:** diapositiva final con la URL del proyecto.

---

## Plan B si falla el internet

1. Abrir la aplicación local con `iniciar.bat` y usar `http://127.0.0.1:5000`.
2. Si tampoco funciona, mostrar las capturas de `docs/capturas/` en este orden:
   - `01-inicio.png`
   - `02-catalogo.png`
   - `03-producto.png`
   - `04-carrito.png`
   - `05-checkout.png`
   - `06-dashboard.png`
   - `07-productos.png`
   - `08-producto-formulario.png`
   - `10-inventario.png`
   - `12-sucursales.png`
3. Mostrar el diagrama `docs/img/modelo-er.png`.

---

## Preguntas probables del jurado

**¿Por qué Flask y no Django?**  
Porque el proyecto requería control fino sobre la estructura, los blueprints y las plantillas, con un aprendizaje profundo del framework. Flask permite construir por capas sin imponer una estructura rígida.

**¿Por qué SQLite y no PostgreSQL?**  
SQLite no requiere servidor y es suficiente para la demostración académica. El código ya soporta PostgreSQL mediante la variable `DATABASE_URL`; para producción se recomienda PostgreSQL por concurrencia y respaldos.

**¿Cómo se protege la información?**  
Contraseñas con hash, CSRF en formularios, cookies HttpOnly/SameSite/Secure, control de acceso por rol, consultas parametrizadas con el ORM y cabeceras de seguridad.

**¿Qué pasa si dos clientes compran el último producto?**  
El checkout valida el stock antes de confirmar. En SQLite las escrituras son serializadas; para mayor concurrencia se usaría PostgreSQL con bloqueo de fila o una validación transaccional del stock.

**¿Cómo se actualiza el inventario?**  
Al confirmar un pedido se descuenta el stock y se registra un movimiento. El módulo de inventario permite entradas, salidas y ajustes con motivo, y cada movimiento queda auditado.

**¿La IA hizo el proyecto?**  
No. La IA se usó como apoyo para depuración, documentación y propuestas de pruebas. El diseño, la implementación, la verificación y las decisiones técnicas fueron del autor.

**¿Qué mejoraría con más tiempo?**  
Pasarela de pagos real, notificaciones automáticas, carga de recetas, seguimiento de entregas, PostgreSQL y una aplicación móvil.

---

## Consejos para exponer

- Habla a un ritmo de **130 a 140 palabras por minuto**; el guion está pensado para eso.
- No leas la diapositiva: el guion es una guía, no un texto para memorizar palabra por palabra.
- Practica la demo dos veces y cronometra. Si te atrasas, acorta la sección de IA o muestra menos módulos del panel.
- Deja **20–30 segundos de margen** para transiciones.
- Si una diapositiva técnica genera dudas, vuelve al ejemplo del negocio: “esto permite que la farmacia venda y controle stock sin planillas”.
- Termina siempre con la URL visible y la invitación a preguntar.
