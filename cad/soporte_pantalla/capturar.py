"""Capturas del soporte desde Fusion: conjunto visto desde atras, perfil, placa de impresion y barra.

Corre dentro de Fusion despues de construir.py. Deja las referencias translucidas y, al terminar,
todo visible otra vez y activo el documento que estaba activo antes.
"""
import os
import time
import traceback

import adsk.core
import adsk.fusion

DIR = '/Users/salvador/Desktop/Repos GitHub/zx6r-analizador/cad/soporte_pantalla'
DOC = 'Soporte pantalla telemetría'
LOG = DIR + '/salida/capturar.log'
IMG = DIR + '/img'
COMP_PLACA = 'Para imprimir'
COMP_BARRA = 'Barra de prueba (imprimir primero)'
SOLO = ''               # nombre de una captura para sacar solo esa; vacio saca todas
RECTAS = ('clavija_hdmi', 'clavija_corriente')      # en la foto van las clavijas en angulo
ANCHO, ALTO = 1600, 1100
OPACIDAD = 0.35


def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write('%s %s\n' % (time.strftime('%H:%M:%S'), msg))


def cuerpos(occ):
    return [occ.component.bRepBodies.item(i) for i in range(occ.component.bRepBodies.count)]


def caja(ocs):
    mn, mx = [1e9] * 3, [-1e9] * 3
    for o in ocs:
        for b in cuerpos(o):
            if not b.isLightBulbOn:
                continue
            bb = b.boundingBox
            for k, (a, c) in enumerate(zip(bb.minPoint.asArray(), bb.maxPoint.asArray())):
                mn[k], mx[k] = min(mn[k], a), max(mx[k], c)
    return mn, mx


def foto(vp, nombre, ocs, direccion, arriba, k=2.3):
    if SOLO and nombre != SOLO:
        return
    mn, mx = caja(ocs)
    c = [(mn[i] + mx[i]) / 2.0 for i in range(3)]
    diag = sum((mx[i] - mn[i]) ** 2 for i in range(3)) ** 0.5
    n = sum(x * x for x in direccion) ** 0.5
    d = [x / n * diag * k for x in direccion]
    ruta = '%s/%s.png' % (IMG, nombre)
    ok = False
    for _ in range(2):                      # la primera tras cambiar visibilidades o camara puede salir mal
        cam = vp.camera
        cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
        cam.isSmoothTransition = False
        cam.target = adsk.core.Point3D.create(c[0], c[1], c[2])
        cam.eye = adsk.core.Point3D.create(c[0] + d[0], c[1] + d[1], c[2] + d[2])
        cam.upVector = adsk.core.Vector3D.create(arriba[0], arriba[1], arriba[2])
        cam.isFitView = False
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        ok = vp.saveAsImageFile(ruta, ANCHO, ALTO)
    log('%s: %s, %d bytes' % (nombre, ok, os.path.getsize(ruta) if os.path.exists(ruta) else -1))


def run(_context):
    app = adsk.core.Application.get()
    previo = app.activeDocument
    t0 = time.time()
    try:
        log('--- inicio')
        doc = None
        for i in range(app.documents.count):
            d = app.documents.item(i)
            if d.name == DOC or d.name.startswith(DOC + ' v'):
                doc = d
        if doc is None:
            raise Exception('%s no esta abierto' % DOC)
        if app.activeDocument.name != doc.name:
            doc.activate()
        des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        root = des.rootComponent
        os.makedirs(IMG, exist_ok=True)
        ocs = [root.occurrences.item(i) for i in range(root.occurrences.count)]
        placa = [o for o in ocs if o.component.name == COMP_PLACA]
        barra = [o for o in ocs if o.component.name == COMP_BARRA]
        conjunto = [o for o in ocs if o.component.name not in (COMP_PLACA, COMP_BARRA)]
        for o in conjunto:
            if o.component.name.endswith('(referencia)'):
                for b in cuerpos(o):
                    b.opacity = OPACIDAD
        rectas = [b for o in conjunto for b in cuerpos(o) if b.name in RECTAS]
        vp = app.activeViewport
        try:
            for b in rectas:
                b.isLightBulbOn = False
            for o in placa + barra:
                o.isLightBulbOn = False
            foto(vp, 'conjunto_atras', conjunto, (0.55, 0.45, 1.0), (0.0, 1.0, 0.0))
            foto(vp, 'conjunto_atras', conjunto, (0.55, 0.45, 1.0), (0.0, 1.0, 0.0))
            foto(vp, 'conjunto_perfil', conjunto, (1.0, 0.08, 0.12), (0.0, 1.0, 0.0), k=2.0)
            foto(vp, 'conjunto_frente', conjunto, (-0.5, 0.35, -1.0), (0.0, 1.0, 0.0))
            for o in placa:
                o.isLightBulbOn = True
            for o in conjunto:
                o.isLightBulbOn = False
            foto(vp, 'placa_impresion', placa, (0.25, -1.0, 0.9), (0.0, 0.0, 1.0), k=1.9)
            for o in placa:
                o.isLightBulbOn = False
            for o in barra:
                o.isLightBulbOn = True
                foto(vp, 'barra_prueba', barra, (0.2, -1.0, 0.75), (0.0, 0.0, 1.0), k=2.2)
        finally:
            for o in ocs:
                o.isLightBulbOn = True
            for b in rectas:
                b.isLightBulbOn = True
        log('LISTO (%.1f s)' % (time.time() - t0))
    except Exception:
        log('ERROR ' + traceback.format_exc())
        raise
    finally:
        try:
            if previo is not None and previo.isValid and app.activeDocument.name != previo.name:
                previo.activate()
        except Exception:
            pass
