"""Exercise only the disposable container via mapped loopback HTTP and HTTPS origin."""
import base64
import json
import os
import urllib.error
import urllib.request
import uuid

BASE = "http://127.0.0.1:18082"
ORIGIN = "https://portfolio.example"
PASSWORD = os.environ["DEMO_ADMIN_PASSWORD"]
cookie, csrf = "", ""
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def req(path, status=200, method="GET", value=None, *, photo=False, override=None, auth=False, origin=ORIGIN, raw=False, use_csrf=True):
    headers = {"Origin": origin, "X-Moron-Request": "1"}
    if auth:
        headers["Cookie"] = cookie
        if use_csrf:
            headers["X-Moron-CSRF"] = csrf
    if override:
        headers["X-HTTP-Method-Override"] = override
    data = None
    if value is not None:
        if "admin/incidents.php" in path:
            boundary = "Portfolio" + uuid.uuid4().hex
            data = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"data\"\r\n\r\n" + json.dumps(value) + "\r\n").encode()
            if photo:
                fixture = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jX1sAAAAASUVORK5CYII=")
                data += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"fixture.png\"\r\nContent-Type: image/png\r\n\r\n").encode() + fixture + b"\r\n"
            data += f"--{boundary}--\r\n".encode()
            headers["Content-Type"] = "multipart/form-data; boundary=" + boundary
        else:
            data = json.dumps(value).encode()
            headers["Content-Type"] = "application/json"
    try:
        response = opener.open(urllib.request.Request(BASE + "/" + path.lstrip("/"), data=data, headers=headers, method=method), timeout=15)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        result = response.read()
        assert response.status == status, f"{method} {path}: expected {status}, got {response.status}"
        return (result if raw else json.loads(result)), response.headers

page, _ = req("/", raw=True)
assert b"DEMO" in page and b"map" in page
page, _ = req("/admin/", raw=True)
assert b"admin-auth" in page
for path in ["js/app.js", "js/admin.js", "styles.css"]:
    req(path, raw=True)
public, _ = req("api/incidents.php")
assert len(public["features"]) == 3
for feature in public["features"]:
    props = feature["properties"]
    assert props["title"].startswith("DEMO")
    photo, _ = req(props["photoUrl"], raw=True)
    assert photo.startswith(b"\x89PNG")
state, _ = req("api/admin/session.php")
assert not state["setupRequired"] and not state["authenticated"]
req("api/admin/incidents.php",401)
req("api/admin/setup.php",403,"POST",{},raw=True)
req("backend/security.php",403,raw=True)
req("api/admin/login.php",403,"POST",{"password":PASSWORD},origin="https://other.example")
login, headers = req("api/admin/login.php",200,"POST",{"password":PASSWORD})
assert login["authenticated"]
csrf = login["csrf"]
issued = headers.get_all("Set-Cookie")
assert len(issued)==1 and "secure" in issued[0].lower() and "httponly" in issued[0].lower()
cookie = issued[0].split(";")[0]
state, _ = req("api/admin/session.php",auth=True)
assert state["authenticated"]
record = {"title":"DEMO Prueba CI","address":"Ubicación ficticia CI","description":"Ejemplo temporal, no denuncia real","categoryId":"calles","longitude":-58.6198,"latitude":-34.6509,"status":"active"}
req("api/admin/incidents.php",403,"POST",record,photo=True,auth=True,use_csrf=False)
data, _ = req("api/admin/incidents.php",201,"POST",record,photo=True,auth=True)
feature = data["feature"]
rid = feature["id"]
public, _ = req("api/incidents.php")
assert any(f["id"] == rid for f in public["features"])
path = f"api/admin/incidents.php?id={rid}"
req(path,200,"POST",{**record,"version":1,"status":"resolved"},auth=True,override="PATCH")
public, _ = req("api/incidents.php")
assert not any(f["id"] == rid for f in public["features"])
req(path,200,"POST",override="DELETE",auth=True)
req("api/admin/logout.php",200,"POST",auth=True)
req("api/admin/incidents.php",401,auth=True)
print("OK: mapa y panel, datos ficticios, fotos, login, cookies HTTPS, CSRF, alta, resolución, archivo y logout.")
