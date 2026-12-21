#!/usr/bin/env python3
"""Revisa que el tablero funcione, sin moto y sin pantalla.

Abre la app con el simulador, le pide datos por la web como lo haría el celular y ve que todo conteste bien:
que cada sensor dé un valor dentro de su rango, que la sesión se guarde y se pueda bajar, que la dirección se
calibre y que la base quede sana al cerrar. Con las dos versiones, revisa también que tengan los mismos sensores,
rangos y umbrales. GitHub lo corre solo cada vez que se sube algo (.github/workflows/revision.yml).

Uso:
    python3 tools/revisar.py             # la de Python, y la de C++ si está compilada
    python3 tools/revisar.py python
    python3 tools/revisar.py cpp

Usa una base temporal: no toca tus datos. Termina con código 1 si algo falla.
"""
import json
import os
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import closing

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CPP = os.path.join(REPO, "cpp", "build", "zx6r")
COMANDOS = {"python": [sys.executable, "-u", os.path.join(REPO, "python", "analizador.py")], "cpp": [CPP]}
ARRANQUE_S = 15     # lo más que puede tardar en contestar la web
DATOS_S = 4         # tiempo leyendo antes de revisar los valores


class Revision:
    """Imprime cada punto revisado y cuenta los que fallan."""

    def __init__(self):
        self.fallas = 0

    def __call__(self, ok, texto, detalle=""):
        print(f"  {'✓' if ok else '✗'} {texto}" + (f": {detalle}" if detalle and not ok else ""), flush=True)
        self.fallas += not ok
        return ok


def puerto_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def pide(url, metodo="GET"):
    """(código, cuerpo) de una petición; un 404 es una respuesta, no un error."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method=metodo), timeout=5) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


def pide_json(url, metodo="GET"):
    codigo, cuerpo = pide(url, metodo)
    if codigo != 200:
        raise ValueError(f"{url} contestó {codigo}: {cuerpo[:200]}")
    return json.loads(cuerpo)


def espera_web(proceso, web):
    fin = time.time() + ARRANQUE_S
    while time.time() < fin and proceso.poll() is None:
        try:
            pide_json(web + "/api/live")
            return True
        except (OSError, ValueError):
            time.sleep(0.2)
    return False


def revisa_web(web, carpeta, punto):
    """Pide todo lo que usa el visor del celular. Regresa los sensores que anuncia la app."""
    vivo = pide_json(web + "/api/live?trace=30")
    punto(vivo["state"] == "sim", "está en modo simulador", vivo["state"])
    ids = [s["id"] for s in vivo["sensors"]]
    punto(len(ids) == 7, "anuncia 7 sensores", ids)
    for s in vivo["sensors"]:
        dato = vivo["values"][s["id"]]
        v = dato["v"]
        punto(v is not None and s["y_min"] <= v <= s["y_max"] and dato["age"] < 2,
              f"{s['name']} da un valor reciente y dentro de su rango", dato)

    with open(os.path.join(REPO, "web", "index.html"), encoding="utf-8") as f:
        punto(pide(web + "/")[1].split() == f.read().split(), "sirve la página de web/index.html")

    sesiones = pide_json(web + "/api/sessions")
    if punto(len(sesiones) == 1 and sesiones[0]["sim"] == 1 and sesiones[0]["samples"] > 0,
             "guarda la sesión, marcada como simulada", sesiones):
        sesion = f"{web}/api/session/{sesiones[0]['id']}"
        datos = pide_json(sesion)
        punto([s["id"] for s in datos["sensors"]] == ids, "la sesión trae los mismos sensores",
              [s["id"] for s in datos["sensors"]])
        punto(all(s["min"] <= s["avg"] <= s["max"] for s in datos["sensors"]), "mínimo ≤ promedio ≤ máximo")
        filas = pide(sesion + ".csv")[1].splitlines()
        punto(filas[0] == "t,sensor,value" and len(filas) > 100, "se baja el CSV", filas[:2])
    punto(pide(web + "/api/session/999999")[0] == 404, "una sesión que no existe da 404")

    r = pide_json(web + "/api/steer/center", "POST")
    punto(r["ok"] and r["calibrated"], "fija el centro de la dirección", r)
    punto(pide_json(web + "/api/steer/invert", "POST")["invert"] != r["invert"], "invierte la dirección")
    punto(os.path.exists(os.path.join(carpeta, "direccion.json")), "guarda la calibración")
    return vivo["sensors"]


def revisa(version, punto):
    print(f"\n{version}")
    with tempfile.TemporaryDirectory() as carpeta:
        puerto, base = puerto_libre(), os.path.join(carpeta, "telemetria.db")
        salida = os.path.join(carpeta, "salida.txt")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("OBD2_", "BTN_"))}
        env.update(OBD2_SIM="1", OBD2_HEADLESS="1", OBD2_DB=base, OBD2_WEB_PORT=str(puerto), PYTHONIOENCODING="utf-8")
        antes = punto.fallas
        sensores = None
        with open(salida, "wb") as f:
            proceso = subprocess.Popen(COMANDOS[version], env=env, stdout=f, stderr=subprocess.STDOUT)
        try:
            web = f"http://127.0.0.1:{puerto}"
            if punto(espera_web(proceso, web), f"abre y contesta en menos de {ARRANQUE_S} s"):
                time.sleep(DATOS_S)
                try:
                    sensores = revisa_web(web, carpeta, punto)
                except (OSError, ValueError, KeyError, TypeError) as e:
                    punto(False, "la web contesta lo esperado", repr(e))
                punto(proceso.poll() is None, "sigue abierta al final", proceso.returncode)
        finally:
            proceso.terminate()
            try:
                codigo = proceso.wait(10)
            except subprocess.TimeoutExpired:
                proceso.kill()
                codigo = proceso.wait()
                punto(False, "cierra cuando se lo piden")
        if version == "cpp":      # Python no atrapa la señal: ahí el código siempre es -SIGTERM
            punto(codigo == 0, "cierra sin error", codigo)
        elif os.name == "posix":
            punto(codigo == -signal.SIGTERM, "cierra sin error", codigo)
        if os.path.exists(base):
            with closing(sqlite3.connect(base)) as con:
                punto(con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
                      and con.execute("SELECT COUNT(*) FROM samples").fetchone()[0] > 0, "la base queda sana")
        else:
            punto(False, "crea la base")
        if punto.fallas > antes:
            with open(salida, encoding="utf-8", errors="replace") as f:
                print("  --- lo que imprimió la app ---\n" + f.read())
    return sensores


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")      # la consola de Windows no trae ✓ en su código de página
    versiones = sys.argv[1:] or ["python"] + (["cpp"] if os.path.exists(CPP) else [])
    if any(v not in COMANDOS for v in versiones):
        print(__doc__)
        return 2
    punto = Revision()
    sensores = {v: revisa(v, punto) for v in versiones}
    if sensores.get("python") and sensores.get("cpp"):
        print("\npython y cpp")
        for a, b in zip(sensores["python"], sensores["cpp"]):
            punto(a == b, f"{a['name']} es igual en las dos", f"\n      python {a}\n      cpp    {b}")
        punto(len(sensores["python"]) == len(sensores["cpp"]), "tienen el mismo número de sensores")
    print(f"\n{punto.fallas} fallas" if punto.fallas else "\nTodo bien")
    return 1 if punto.fallas else 0


if __name__ == "__main__":
    sys.exit(main())
