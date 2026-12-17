"""API smoke test; requires a brand-new, disposable MariaDB and loopback PHP instance."""
import base64
import http.cookiejar
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE = os.environ.get("MORON_TEST_URL", "http://127.0.0.1:8080").rstrip("/")
assert urllib.parse.urlsplit(BASE).hostname in ("127.0.0.1", "localhost", "::1")
assert os.environ.get("MORON_TEST_DISPOSABLE") == "yes", "Use a fresh test database only."
TOKEN = os.environ["ADMIN_SETUP_TOKEN"]
PASSWORD = secrets.token_urlsafe(32)
cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(cookie_jar))
ORIGIN = urllib.parse.urlsplit(BASE).scheme + "://" + urllib.parse.urlsplit(BASE).netloc
csrf = None


def req(path, status=200, method="GET", value=None, photo=False, override=None, use_csrf=True, raw=False):
    url = BASE + "/" + path.lstrip("/")
    headers = {"Accept": "application/json"}
    data = None
    if method != "GET":
        headers.update({"X-Moron-Request": "1", "Origin": ORIGIN})
        if csrf and use_csrf:
            headers["X-Moron-CSRF"] = csrf
    if override:
        headers["X-HTTP-Method-Override"] = override
    if value is not None:
        if photo or "admin/incidents.php" in path:
            boundary = "MoronTest" + uuid.uuid4().hex
            data = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"data\"\r\n\r\n"
                    + json.dumps(value) + "\r\n").encode()
            if photo:
                # Synthetic 1x1 PNG, never a public report or image of a real person.
                png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jX1sAAAAASUVORK5CYII=")
                data += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"fixture.png\"\r\nContent-Type: image/png\r\n\r\n").encode() + png + b"\r\n"
            data += f"--{boundary}--\r\n".encode()
            headers["Content-Type"] = "multipart/form-data; boundary=" + boundary
        else:
            data = json.dumps(value).encode()
            headers["Content-Type"] = "application/json"
    try:
        response = opener.open(urllib.request.Request(url, data=data, headers=headers, method=method), timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        result = response.read()
        assert response.status == status, f"{method} {path} expected {status}, got {response.status}: {result[:200]!r}"
        return result if raw else json.loads(result)


assert req("api/incidents.php")["features"] == []
state = req("api/admin/session.php")
assert state["setupRequired"] and not state["authenticated"], "Database must be fresh."
req("api/admin/incidents.php", status=401)
req("api/search.php?q=x", status=400)
auth = req("api/admin/setup.php", method="POST", value={"password": PASSWORD, "setupToken": TOKEN})
csrf = auth["csrf"]
assert auth["authenticated"] and req("api/admin/session.php")["authenticated"]
assert req("api/admin/incidents.php")["features"] == []
record = {"title": "Registro de prueba CI", "address": "Ubicación ficticia CI", "description": "Solo prueba aislada, no es un reporte real", "categoryId": "calles", "longitude": -58.6198, "latitude": -34.6509, "status": "active"}
req("api/admin/incidents.php", status=403, method="POST", value=record, photo=True, use_csrf=False)
req("api/admin/incidents.php", status=400, method="POST", value={**record, "longitude": 0, "latitude": 0}, photo=True)
feature = req("api/admin/incidents.php", status=201, method="POST", value=record, photo=True)["feature"]
incident_id = feature["id"]
photo_path = feature["properties"]["photoUrl"]
assert urllib.parse.urlsplit(photo_path).path.startswith(urllib.parse.urlsplit(BASE).path + "/api/"), "Unexpected photo path"
relative_photo = photo_path.removeprefix(urllib.parse.urlsplit(BASE).path)
assert req(relative_photo, raw=True).startswith(b"\x89PNG")
assert req("api/incidents.php")["features"][0]["id"] == incident_id
path = f"api/admin/incidents.php?id={incident_id}"
req(path, status=409, method="POST", override="PATCH", value={**record, "version": 0})
resolved = req(path, method="POST", override="PATCH", value={**record, "status": "resolved", "version": 1})["feature"]
assert resolved["properties"]["version"] == 2
assert req("api/incidents.php")["features"] == []
assert req("api/admin/incidents.php")["features"][0]["properties"]["status"] == "resolved"
assert req(path, method="POST", override="DELETE")["ok"]
assert req("api/admin/incidents.php")["features"] == []
req(relative_photo, status=404)
assert req("api/admin/logout.php", method="POST")["ok"]
assert not req("api/admin/session.php")["authenticated"]
req("api/admin/incidents.php", status=401)
auth = req("api/admin/login.php", method="POST", value={"password": PASSWORD})
assert auth["authenticated"]
print("OK: acceso público, activación, sesión, CSRF, territorio, alta, foto, revisión, resolución, archivo y login")
