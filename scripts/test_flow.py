"""Prueba end-to-end de la app Sazon Criolla: registro, carrito, checkout,
mis pedidos, login staff, panel de cocina y cambio de estado.

Uso:
    venv\\Scripts\\python.exe scripts\\test_flow.py
"""
import re
import sys
import time

import requests

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE = "http://127.0.0.1:8000"
OK = "[OK]"
FAIL = "[FALLO]"


def csrf_from_html(html):
    m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html)
    return m.group(1) if m else None


def prime_csrf(sess):
    r = sess.get(f"{BASE}/login/")
    return csrf_from_html(r.text)


def check(label, condition):
    print(f"{OK if condition else FAIL} {label}")
    return condition


def main():
    s = requests.Session()
    username = f"cliente_test_{int(time.time())}"

    print("=== 1. Registro de cliente ===")
    token = prime_csrf(s)
    r = s.post(f"{BASE}/registro/", data={
        "csrfmiddlewaretoken": token,
        "username": username,
        "email": f"{username}@demo.com",
        "password1": "ClaveSegura123",
        "password2": "ClaveSegura123",
    }, headers={"Referer": f"{BASE}/registro/", "X-CSRFToken": s.cookies.get("csrftoken", "")})
    check(f"Registro y auto-login de '{username}'", r.status_code == 200 and username in r.text)

    print("\n=== 2. Agregar plato al carrito ===")
    csrf_tok = s.cookies.get("csrftoken", "")
    r = s.post(f"{BASE}/carrito/agregar/1/", data={
        "csrfmiddlewaretoken": csrf_tok, "cantidad": 2, "next": "/",
    }, headers={"Referer": BASE + "/", "X-CSRFToken": csrf_tok})
    check("Plato agregado al carrito", r.status_code == 200)

    print("\n=== 3. Ver carrito ===")
    r = s.get(f"{BASE}/carrito/")
    check("Carrito muestra el total calculado", r.status_code == 200 and "Total" in r.text)

    print("\n=== 4. Checkout (crear pedido) ===")
    csrf_tok = s.cookies.get("csrftoken", "")
    r = s.post(f"{BASE}/checkout/", data={
        "csrfmiddlewaretoken": csrf_tok, "mesa": 9, "notas": "Pedido de prueba automatizada",
    }, headers={"Referer": f"{BASE}/checkout/", "X-CSRFToken": csrf_tok})
    check("Pedido creado y redirigido a su detalle", r.status_code == 200 and "Pedido #" in r.text)

    print("\n=== 5. Historial 'Mis pedidos' ===")
    r = s.get(f"{BASE}/mis-pedidos/")
    check("El pedido nuevo aparece en el historial del cliente", r.status_code == 200 and "Mesa 9" in r.text)

    print("\n=== 6. Login como staff y panel de cocina ===")
    s2 = requests.Session()
    token = prime_csrf(s2)
    csrf_tok2 = s2.cookies.get("csrftoken", "")
    r = s2.post(f"{BASE}/login/", data={
        "csrfmiddlewaretoken": token, "username": "admin", "password": "admin12345",
    }, headers={"Referer": f"{BASE}/login/", "X-CSRFToken": csrf_tok2})
    check("Login del staff exitoso", r.status_code == 200)

    r = s2.get(f"{BASE}/cocina/")
    check("El pedido nuevo aparece en el panel de cocina", r.status_code == 200 and "Mesa 9" in r.text)

    print("\n=== 7. Cambiar estado desde cocina ===")
    csrf_tok2 = s2.cookies.get("csrftoken", "")
    m = re.search(r'cocina/(\d+)/estado', r.text)
    pedido_id = m.group(1) if m else None
    if check("Se detecta el ID del pedido en el HTML del panel", pedido_id is not None):
        r2 = s2.post(f"{BASE}/cocina/{pedido_id}/estado/", data={
            "csrfmiddlewaretoken": csrf_tok2, "estado": "en_preparacion",
        }, headers={"Referer": f"{BASE}/cocina/", "X-CSRFToken": csrf_tok2})
        check("POST cambiar estado responde correctamente", r2.status_code == 200)
        r3 = s2.get(f"{BASE}/cocina/")
        check("El nuevo estado 'En preparación' se refleja en cocina", "En preparación" in r3.text)

    print("\n=== 8. API: acceso sin autenticacion debe rechazarse ===")
    r = requests.get(f"{BASE}/api/v1/pedidos/")
    check("GET /api/v1/pedidos/ sin token devuelve 403", r.status_code == 403)

    print("\nTodas las pruebas del flujo end-to-end finalizaron.")


if __name__ == "__main__":
    main()
