# COPIER Servicio Técnico · 0.1.0

Primera versión para ERPNext v16. Un folio identifica cada estancia del equipo en el taller, desde la recepción hasta la entrega. La orden vincula al cliente de ERPNext y conserva el teléfono de contacto, los datos del equipo, los accesorios recibidos, la inspección y el motivo de ingreso.

## Operación en Desk

1. Busca **COPIER Orden de Servicio** y crea una orden. Al guardarla se genera un folio con formato `ST-AAAA-00001`.
2. En **Bitácora**, agrega eventos de Actualización, Diagnóstico, Cotización, Autorización, Trabajo realizado o Pruebas. El servidor registra la fecha y el usuario al guardar. Para aclarar un evento guardado, agrega otro evento con la corrección.
3. Usa **Cobro al cliente (MXN)** para anotar el importe a cobrar por los servicios del evento. Para un evento sin cobro puedes dejar el campo en cero. La bitácora no genera facturas, pagos ni movimientos de inventario.
4. Para entregar, registra un evento **Salida** con el resultado para el cliente, la persona que recibe el equipo y, cuando corresponda, los accesorios devueltos. La orden pasa a **Entregado**. La fecha de entrega se registra al guardar el evento.
5. Si el equipo vuelve por garantía, crea una orden con tipo de ingreso **Reingreso por garantía**. Indica la orden original, el mismo cliente y el mismo número de serie si estaba registrado. Captura el estado físico y los accesorios como en cualquier recepción. La cobertura comienza **Pendiente de revisión** y se puede marcar **Aceptada** o **Rechazada** durante el seguimiento.
6. En la lista de órdenes, **Buscar folio** permite escribir el identificador o capturarlo con un lector que funcione como teclado. El escaneo requiere que el código de barras contenga el folio generado por ERPNext.

En esta versión el acceso se concede a **System Manager**. La orden solo registra si el equipo requiere acceso. Las contraseñas deben gestionarse fuera de este documento. La bitácora se oculta en la impresión estándar para proteger las notas internas.

## Instalación de prueba

El ZIP contiene el código fuente de una app interna. No es un archivo para **Data Import**. Está dirigido a Frappe 16.27.0 y ERPNext 16.28.0. La instalación y la interfaz aún deben verificarse en un sitio de pruebas con esas versiones.

- En un Bench de desarrollo con ERPNext instalado, registra la app con `bench get-app /ruta/al/repositorio/copier_servicio`. La ruta debe apuntar a un repositorio Git que contenga la carpeta descomprimida como raíz. Luego ejecuta `bench --site SITIO_DE_PRUEBAS install-app copier_servicio`.
- Si el sitio de pruebas usa una imagen de producción de **frappe_docker**, incorpora la app al `apps.json` y construye una imagen personalizada de pruebas. Usa versiones compatibles de Frappe y ERPNext. Levanta el sitio con esa imagen y ejecuta el mismo comando de instalación dentro del servicio backend. Guía oficial de construcción: https://frappe.github.io/frappe_docker/02-setup/02-build-setup.html

## Prueba en el sitio

- Registra una recepción, anota un diagnóstico y un cobro de prueba de **$450.00**. Guarda y verifica el folio y el historial.
- Intenta registrar la salida sin indicar quién recibe. Luego completa ese dato y verifica que la orden quede entregada y con fecha de salida.
- Crea un reingreso por garantía. Comprueba que el nuevo folio enlace a la orden original y que ambas órdenes se puedan consultar.
- Intenta modificar un evento guardado y prueba **Buscar folio** desde la lista.

Para una siguiente versión quedan los permisos de mostrador y técnicos, el comprobante de recepción y entrega con código de barras y la vinculación con cotizaciones, facturas y refacciones.
