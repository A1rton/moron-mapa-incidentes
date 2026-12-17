# Pruebas reproducibles

Las automatizaciones de [CI](../.github/workflows/ci.yml) se ejecutan en una base temporal y con datos sintéticos. No requieren credenciales de producción ni consultas externas a Georef.

| Prueba | Comando / entorno |
| --- | --- |
| Dominio JavaScript | `node --test tests/domain.test.mjs` con Node 22+ |
| Sintaxis JavaScript | `node --experimental-default-type=module --check js/app.js` (CI recorre todos los módulos) |
| Dominio PHP | `php tests/domain.php` con PHP 8.1+ |
| Sintaxis PHP | `find . -name '*.php' -print0 \| xargs -0 -n 1 php -l` en shell Unix |
| API y base | `python3 tests/api_smoke.py` exclusivamente en el entorno temporal de CI descrito abajo |

Se comprueban límites del partido (incluido el anillo cerrado y puntos externos), coordenadas inválidas, filtros y avisos de proximidad, estado de sesión, rechazo de accesos no autenticados, activación, CSRF, alta con fotografía, conflicto de versión, resolución y archivo.

## Integración

El workflow crea una base MariaDB limpia con `sql/schema.sql`, configura un token de activación temporal, inicia PHP en loopback y ejecuta el recorrido de API. El script rechaza servidores que no estén en loopback y solicita una confirmación de entorno descartable. Nunca lo ejecutes contra tu base de uso diario: crea una cuenta y modifica registros de prueba.

La búsqueda externa válida no se ejecuta en CI; se verifica el rechazo de una consulta corta sin contactar a Georef. La cartografía externa, permisos del navegador y geolocalización real se revisan manualmente.

## Evidencia de una revisión

Abrí [Actions](https://github.com/A1rton/moron-mapa-incidentes/actions) y comprobá que la ejecución del commit de interés termina correctamente. No confundas las pruebas añadidas con un resultado verificado ni una prueba de API con una auditoría integral de seguridad.
