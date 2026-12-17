# Contrato HTTP

Las rutas son relativas a la instalación. Ejemplo: si la aplicación está en `/moron/`, el endpoint público queda en `/moron/api/incidents.php`. El frontend utiliza las mismas rutas. El formato de incidentes es GeoJSON con coordenadas **[longitud, latitud]**.

## Consulta pública

| Método y ruta | Respuesta |
| --- | --- |
| GET `api/incidents.php` | FeatureCollection de incidentes con estado active. |
| GET `api/search.php?q=...` | JSON con `results`, `attribution` y `approximate`. Consulta de 3 a 160 bytes; el servidor filtra departamento 06568 y polígono y usa caché. |
| GET `api/photos.php?id=UUID` | Bytes de imagen JPEG, PNG o WebP vinculada a un incidente no archivado. |

Ejemplo de respuesta mínima válida para una base nueva:

```json
{"type":"FeatureCollection","features":[]}
```

Los elementos incorporan ID, Point y propiedades de título, categoría, ubicación textual, estado, foto, marcas de tiempo y versión. No se envían contraseñas ni tokens de administración.

## Administración

| Método y ruta | Propósito |
| --- | --- |
| GET `api/admin/session.php` | Estado de sesión, necesidad de activación y CSRF si corresponde. |
| POST `api/admin/setup.php` | Primera cuenta, solo con activación habilitada, token privado y contraseña válida. |
| POST `api/admin/login.php` | Login; cookie de sesión HttpOnly y CSRF de respuesta. |
| POST `api/admin/logout.php` | Cerrar sesión y revocar el token. |
| GET `api/admin/incidents.php` | Listado autenticado de activos y resueltos. |
| POST `api/admin/incidents.php` | Alta: multipart con campo `data` (JSON) y `photo` obligatoria. |
| POST `api/admin/incidents.php?id=UUID` + `X-HTTP-Method-Override: PATCH` | Edición multipart, incluye versión vigente; foto opcional. |
| DELETE `api/admin/incidents.php?id=UUID` | Archivo lógico; también admite POST con override DELETE. |

Las acciones de escritura requieren `X-Moron-Request: 1`, verificación del origen cuando esté presente y, para sesión ya autenticada, el token `X-Moron-CSRF`. Setup y login utilizan cuerpo JSON; no comparten el token de activación ni la contraseña públicamente.

### Ejemplo de campos de un alta (solo prueba local, no es un reporte real)

```json
{
  "title": "Ejemplo de prueba",
  "categoryId": "calles",
  "address": "Ubicación ficticia de prueba",
  "description": "Registro sintético para comprobar el sistema.",
  "longitude": -58.6198,
  "latitude": -34.6509,
  "status": "active"
}
```

La foto debe pesar hasta 2 MiB y tener un formato admitido. Para edición se agrega `version`. Las categorías admitidas son transito, alumbrado, calles, residuos, seguridad y otros. Los puntos se comprueban contra GeoJSON del partido. La respuesta de alta contiene `feature` y código 201; las ediciones válidas incrementan la versión.

## Errores

En general la respuesta JSON contiene `error`. Los casos previstos incluyen 400 (datos incorrectos), 401 (sesión/credencial), 403 (origen, activación o CSRF), 404 (recurso no disponible), 405 (método no permitido), 409 (conflicto de edición o activación), 413 (foto demasiado grande), 415 (foto sin formato admitido), 429 (límite de solicitudes), 500 (error interno) y 503 (servicio de geocodificación no disponible).

Ver implementaciones en [api/](../api/) y [backend/](../backend/), y la [guía de pruebas](PRUEBAS.md). Los ejemplos no autorizan escrituras sobre una instancia pública.
