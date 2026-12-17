# Demo interactiva online (portafolio)

La demo de solo lectura sigue disponible para instalaciones locales. Este segundo contenedor incorpora el **panel real**, una base MariaDB privada y un conjunto de tres registros ficticios, con imágenes ilustrativas que no corresponden a denuncias. Mantiene el mapa público abierto, deshabilita la activación de cuentas vía web y requiere contraseña para la administración. Los usuarios autorizados pueden dar de alta, editar, resolver y archivar pruebas; usá solo datos e imágenes ficticios.

## Publicación actual en Railway

- Mapa: https://moron-demo-production.up.railway.app/
- Panel: https://moron-demo-production.up.railway.app/admin/ (solicitar contraseña al titular por canal privado).
- Servicio Docker de `main`, `Dockerfile.interactive`, puerto 10000, verificación de salud en `/`, suspensión por inactividad y límite de 0,5 GB de memoria. Variables `DEMO_PUBLIC_ORIGIN` con el origen HTTPS y `DEMO_ADMIN_PASSWORD` generada en el proveedor; no versionar valores privados.
- Publicación comprobada el 2026-12-17: despliegue exitoso, API devuelve tres incidentes ficticios, mapa y filtros visibles, acceso al panel muestra formulario protegido. La prueba integrada del contenedor verifica operaciones administrativas. No hay garantía de tiempo de carga o continuidad fuera de la cuota; revisar el consumo y cambiar al plan gratuito recurrente al terminar la prueba si corresponde. En la verificación web se utilizó el mapa de respaldo Leaflet.

## Alternativa de publicación en Render

En https://dashboard.render.com/, conectar este repositorio a un Blueprint y elegir main después de integrar los cambios. render.yaml solicita un servicio Docker gratuito con una contraseña aleatoria (DEMO_ADMIN_PASSWORD bajo Environment). Render detecta el puerto y proporciona el origen HTTPS. No publiques la contraseña ni la pases por el código. El enlace del servicio es el mapa público; agregá /admin/ para el panel. Compartí la contraseña solo de manera privada con evaluadores de confianza. HTTPS termina en el proveedor y el backend usa el origen canónico para proteger las cookies y CSRF, sin confiar en encabezados de proxy del cliente.

## Límites

La base es local al contenedor y se inicializa desde cero en cada arranque. Los registros de prueba son compartidos por usuarios autorizados y pueden desaparecer con la suspensión o un reinicio del servicio. Para restaurar los ejemplos, reiniciá el servicio. No importes datos municipales reales, archivos personales ni una base de producción. El hosting gratuito suspende instancias inactivas y tiene límites de recursos y horas; no garantiza disponibilidad comercial.

No hay modificación de los reportes o fotos originales de una instalación local. La capa de mapa y la búsqueda dependen de proveedores externos (OpenFreeMap/OSM, GeoRef). Si un proveedor falla, se debe verificar la conectividad y los mensajes de error. Para producción: infraestructura persistente, credenciales individuales, copias de seguridad, seguridad y disponibilidad adecuadas.

## Pruebas

El workflow adicional comprueba el contenedor de 512 MB, carga de mapa y panel, semillas, cookies seguras tras el proxy, login, CSRF, edición y archivo de un registro, rechazo de rutas privadas y de la activación web. El flujo del navegador y el dominio real se verificarán en el alojamiento antes de difundir el enlace. 
