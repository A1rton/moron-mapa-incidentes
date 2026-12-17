# Arquitectura y decisiones

## Vista general

```mermaid
flowchart LR
    V["Visitante"] --> M["Mapa • JavaScript / MapLibre / Leaflet"]
    U["Administrador"] --> P["Panel • PHP + JavaScript"]
    M -->|"GET incidentes / fotos / búsqueda"| API["API HTTP • PHP"]
    P -->|"Sesiones + CSRF + operaciones"| API
    API -->|"PDO / transacciones"| DB[("MySQL / MariaDB")]
    API -->|"Búsqueda filtrada y caché"| G["Georef"]
    M --> T["Proveedores de cartografía"]
    M --> LOC["Geolocalización del dispositivo"]
```

El cliente visualiza incidentes activos y filtra categorías. El panel permite gestionar incidentes persistentes; no debe confundirse con un portal público de denuncias. Los avisos de cercanía se calculan en el dispositivo.

| Área | Fuente |
| --- | --- |
| Página y controlador | [index.php](../index.php), [js/app.js](../js/app.js) |
| Motores de mapa | [js/engine.js](../js/engine.js), [js/leaflet-engine.js](../js/leaflet-engine.js), [js/mapbox-engine.js](../js/mapbox-engine.js) |
| Dominio geográfico | [js/territory.js](../js/territory.js), [backend/incident_helpers.php](../backend/incident_helpers.php), [data/moron.geojson](../data/moron.geojson) |
| Filtros y avisos | [js/incidents.js](../js/incidents.js), [js/proximity.js](../js/proximity.js) |
| Administración | [admin/index.php](../admin/index.php), [js/admin.js](../js/admin.js) |
| Seguridad, DB y rutas | [backend/security.php](../backend/security.php), [backend/config.php](../backend/config.php), [backend/database.php](../backend/database.php), [backend/paths.php](../backend/paths.php) |
| Contrato y persistencia | [API](API.md), [SQL](../sql/schema.sql) |

## Datos

```mermaid
erDiagram
    INCIDENTS ||--|| PHOTO_BLOBS : "photo_id lógico único"
    INCIDENTS {
        char id PK
        string title
        string category_id
        double longitude
        double latitude
        string status
        char photo_id UK
        int version
    }
    PHOTO_BLOBS {
        char id PK
        string mime
        blob bytes
    }
    ADMINS {
        int id PK
        string password_hash
    }
    SESSIONS {
        char token_hash PK
        char csrf_token
        bigint expires_at
    }
    SEARCH_CACHE {
        char id PK
        text result_json
        bigint expires_at
    }
    RATE_LIMITS {
        string id PK
        int hits
        bigint expires_at
    }
```

El vínculo entre incidente y fotografía es lógico (índice único y operaciones transaccionales); el esquema actual no define una clave foránea entre esas tablas. La sesión única administrativa se comprueba en servidor. El código almacena hashes de token de sesión y de contraseña, no la contraseña en claro.

## Decisiones

| Decisión | Justificación y límite |
| --- | --- |
| GeoJSON WGS84 y validación del polígono real | Mantener coherencia entre frontend y backend, no confundir caja de cámara con límite territorial. |
| Georef en servidor, acotado a Morón | Normalizar resultados y cachear búsquedas. Las direcciones son aproximadas y dependen de un servicio externo. |
| PDO y transacciones | Evitar concatenación dinámica de datos y mantener consistente el alta/edición con fotografía. |
| Sesión HttpOnly, CSRF y control de versión | Separar consulta pública de escritura autenticada, reducir solicitudes cruzadas y detectar ediciones obsoletas. El archivo usa una versión propia incrementada en servidor. |
| Estado active/resolved/archived | Conservar el historial sin mostrar incidencias resueltas o archivadas en el mapa público. |
| Fotos en BLOB | Datos y foto pueden confirmarse en la misma transacción; aumenta tamaño de la base y exige backups. |
| Rutas relativas | Facilitar ejecución en subcarpetas de XAMPP. |

## Recorrido de evaluación

1. Instalar mediante [README](../README.md) o iniciar una demo de solo lectura aislada siguiendo [la guía](DEMO-ONLINE.md).
2. Navegar por el partido, buscar una dirección, probar categorías y permisos de geolocalización.
3. En desarrollo local, activar una cuenta propia; crear un incidente de prueba, editarlo, resolverlo y archivarlo. Comprobar el mapa después de cada transición. Nunca simular un reporte ciudadano real en una publicación pública.
4. Leer el contrato de [API](API.md) y la implementación de validación en servidor.
5. Ejecutar [pruebas](PRUEBAS.md). Revisar los resultados del commit que se presenta, no solo comprobar que existe un workflow.

## Límites

Prototipo académico, sin integración oficial con una municipalidad ni disponibilidad garantizada. Las teselas, búsquedas y geolocalización pueden fallar según red, permisos y proveedores. El despliegue público debe usar configuración de producción, datos de prueba revisados, HTTPS y administración restringida. La documentación no equivale a una auditoría de seguridad completa.
