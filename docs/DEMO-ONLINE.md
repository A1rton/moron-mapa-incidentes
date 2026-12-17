# Demo online

El proyecto requiere PHP y MySQL/MariaDB para su funcionalidad completa. **GitHub Pages no ejecuta PHP.** La modalidad de publicación recomendada para un portafolio es un mapa público de solo lectura, con administración inaccesible y una base de demostración aislada.

## Preparación local de la demo

No se publica ningún token de activación; en desarrollo hay que generar uno privado siguiendo [ADMIN-NOTA.txt](../ADMIN-NOTA.txt). Si una instalación ya utilizó el token anterior, debe dejar de utilizarlo en cualquier despliegue y revisar si quedaron cuentas no autorizadas.

El contenedor de [Dockerfile](../Dockerfile) sirve el mapa y su API pública; deniega `/admin/`, `/api/admin/` y `/backend/`. No incluye notas locales de activación, archivos SQL ni pruebas en el directorio HTTP. No reemplaza el flujo de XAMPP del README.

Con Docker y Compose instalados:

```sh
cp .env.demo.example .env.demo
# Editá .env.demo y asigná dos contraseñas fuertes y distintas.
docker compose --env-file .env.demo -f compose.demo.yml up -d --build
```

Abrí `http://127.0.0.1:8080/`. El puerto se vincula únicamente al equipo local. MariaDB no publica ningún puerto. La primera ejecución inicializa la base vacía y usa un volumen persistente. Para detener sin borrar la base:

```sh
docker compose --env-file .env.demo -f compose.demo.yml down
```

Para cambiar la configuración de acceso a la base ya inicializada, gestioná la contraseña y el usuario en MariaDB; modificar solo las variables no cambia cuentas existentes.

La demo vacía permite recorrer el mapa y buscar direcciones cuando la red y los proveedores están disponibles. Para mostrar incidentes, preparar en una base separada un conjunto sintético sin datos de personas, fotografías reales ajenas ni reportes que puedan confundirse con información de servicio oficial. Rotularlos como demostraciones. No habilitar un administrador público para poblarlos.

## Publicación en un alojamiento

Para tener una URL accesible a reclutadores, se necesita un proveedor que ejecute un contenedor PHP/Apache (o equivalente) y una base compatible, o un servidor bajo control propio. No hay un alojamiento todavía configurado en este repositorio.

1. Crear una base exclusiva y aplicar `sql/schema.sql` con un usuario de instalación; crear un usuario runtime de permisos mínimos.
2. Configurar `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` y `MORON_APP_ENV=production` en el alojamiento, fuera de Git. Dejar `ADMIN_SETUP_TOKEN` ausente para una demo pública de solo lectura.
3. Dar acceso privado entre el backend y la base. No exponer el puerto de MySQL.
4. Desplegar `Dockerfile` detrás de HTTPS con dominio autorizado, límites de solicitudes y sin acceso a rutas de administración. Si se usa un servidor distinto, trasladar esas mismas restricciones. No usar el servidor de desarrollo `php -S` públicamente.
5. Configurar persistencia y backups. Revisar los términos y atribución de las teselas, las políticas de Georef y el permiso de ubicación.
6. Probar acceso sin sesión, filtros, búsqueda, dispositivo móvil, API pública, que admin/backend devuelvan 403 o 404, y que no se expongan archivos de configuración ni datos privados.
7. Añadir la URL real al README únicamente tras comprobar la publicación.

La ubicación necesita un contexto seguro (HTTPS o entorno local permitido por el navegador). Este sitio es académico y no es un canal para comunicar incidentes reales ni emergencias. La implementación actual no expone el panel desde el contenedor de demo; su evaluación completa se realiza localmente o en un entorno privado separado.

## Demo con acceso al panel

Si se requiere que un evaluador pruebe las operaciones de administración, usar el [contenedor interactivo independiente](DEMO-INTERACTIVA.md). Este entorno no reemplaza el despliegue local de solo lectura ni una instalación municipal real.
