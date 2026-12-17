"""Construye el soporte de la pantalla en Autodesk Fusion a partir de geometria.py.

Corre dentro de Fusion, un paso por llamada (el cliente pone PASO y llama run):

    sondear     solo lee: documentos abiertos y cual esta activo.
    crear       documento nuevo DOC en Default Project.
    abrir       abre DOC desde Default Project si no esta abierto.
    construir   mete las piezas, las referencias, la placa de impresion y la barra de prueba.
    barra       agrega solo la barra de prueba a un documento ya construido, la revisa y saca su STL.
    verificar   un solo solido por pieza, volumen contra el calculado y choques por booleana.
    exportar    STL por pieza orientada para imprimir, STEP del conjunto y 3MF de la placa.
    guardar     guarda una version nueva.

Cada paso escribe en LOG y termina con LISTO o ERROR. Al terminar deja activo el documento que
estaba activo antes, para no estorbar a otro trabajo que use el mismo Fusion.
Marco del modelo: X = u, Y = v, Z = w (ver geometria.py). La API trabaja en cm.
"""
import importlib
import os
import sys
import time
import traceback

import adsk.core
import adsk.fusion

DIR = '/Users/salvador/Desktop/Repos GitHub/zx6r-analizador/cad/soporte_pantalla'
DOC = 'Soporte pantalla telemetría'
DESCRIPCION = 'Soporte impreso con abrazadera a tubo para la pantalla de telemetría (Newhaven NHD-7.0-HDMI-HR-RSXP)'
PASO = 'sondear'
SALIDA = DIR + '/salida'
LOG = SALIDA + '/construir.log'
NOTA = 'Soporte de pantalla: piezas, referencias y placa de impresión'

COMP_PLACA = 'Para imprimir'
COMP_BARRA = 'Barra de prueba (imprimir primero)'
REFERENCIAS = ('Pantalla NHD-7.0-HDMI-HR (referencia)', 'Clavijas, espacio libre (referencia)',
               'Tubo (referencia)', 'Tornillería M5 (referencia)')

_t0 = time.time()


def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write('%s [%s] %s\n' % (time.strftime('%H:%M:%S'), PASO, msg))


def geometria():
    if DIR not in sys.path:
        sys.path.insert(0, DIR)
    import geometria as g
    return importlib.reload(g)


def buscar_doc(app):
    for i in range(app.documents.count):
        d = app.documents.item(i)
        if d.name == DOC or d.name.startswith(DOC + ' v'):
            return d
    return None


def diseno(doc):
    return adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))


# ---------------------------------------------------------------- solidos temporales
def P(p):
    return adsk.core.Point3D.create(p[0] / 10.0, p[1] / 10.0, p[2] / 10.0)


def V(v):
    return adsk.core.Vector3D.create(v[0], v[1], v[2])


OPERACION = None


def tb(s, ruta='raiz'):
    """Convierte un solido de geometria.py en un cuerpo temporal de Fusion."""
    TB = adsk.fusion.TemporaryBRepManager.get()
    if s.tipo == 'caja':
        obb = adsk.core.OrientedBoundingBox3D.create(P(s.c), V(s.e1), V(s.e2), s.l[0] / 10.0, s.l[1] / 10.0, s.l[2] / 10.0)
        return TB.createBox(obb)
    if s.tipo == 'cil':
        return TB.createCylinderOrCone(P(s.p1), s.r1 / 10.0, P(s.p2), s.r2 / 10.0)
    op = {'union': adsk.fusion.BooleanTypes.UnionBooleanType,
          'inter': adsk.fusion.BooleanTypes.IntersectionBooleanType,
          'resta': adsk.fusion.BooleanTypes.DifferenceBooleanType}[s.tipo]
    base = tb(s.h[0], ruta + '/0')
    for i, h in enumerate(s.h[1:], 1):
        try:
            TB.booleanOperation(base, tb(h, '%s/%d' % (ruta, i)), op)
        except Exception as e:
            raise Exception('booleana %s fallo en %s/%d (%s): %s' % (s.tipo, ruta, i, h.tipo, e))
    return base


def matriz(T):
    R, t = T
    m = adsk.core.Matrix3D.create()
    for i in range(3):
        for j in range(3):
            m.setCell(i, j, R[i][j])
        m.setCell(i, 3, t[i] / 10.0)
    return m


def movido(cuerpo, T):
    TB = adsk.fusion.TemporaryBRepManager.get()
    c = TB.copy(cuerpo)
    TB.transform(c, matriz(T))
    return c


def cruce(a, b):
    """Volumen comun en mm3 entre dos cuerpos (de documento o temporales)."""
    TB = adsk.fusion.TemporaryBRepManager.get()
    c = TB.copy(a)
    try:
        TB.booleanOperation(c, TB.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    except Exception as e:
        return 'error: %s' % e
    try:
        return c.volume * 1000.0 if c.lumps.count else 0.0
    except Exception:
        return 0.0


def meter(root, nombre_comp, cuerpos):
    """Componente nuevo con un base feature. cuerpos: [(nombre, cuerpo temporal)]. Los nombres se
    reasignan por caja despues de finishEdit, porque dentro del base feature a veces se pierden."""
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = nombre_comp
    claves = [(n, c.boundingBox.minPoint.copy(), c.boundingBox.maxPoint.copy()) for n, c in cuerpos]
    bf = comp.features.baseFeatures.add()
    bf.name = nombre_comp
    bf.startEdit()
    for _, c in cuerpos:
        comp.bRepBodies.add(c, bf)
    bf.finishEdit()
    libres = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count)]
    for n, mn, mx in claves:
        mejor = min(libres, key=lambda b: b.boundingBox.minPoint.distanceTo(mn) + b.boundingBox.maxPoint.distanceTo(mx))
        libres.remove(mejor)
        mejor.name = n
    return comp


def componente(root, nombre):
    for i in range(root.occurrences.count):
        c = root.occurrences.item(i).component
        if c.name == nombre:
            return c
    return None


def cuerpo(comp, nombre):
    for i in range(comp.bRepBodies.count):
        b = comp.bRepBodies.item(i)
        if b.name == nombre:
            return b
    return None


# ---------------------------------------------------------------- pasos
def paso_sondear(app):
    log('Fusion %s' % app.version)
    act = app.activeDocument
    log('activo: %s' % (act.name if act else None))
    for i in range(app.documents.count):
        d = app.documents.item(i)
        log('abierto: %s | guardado=%s | modificado=%s' % (d.name, d.isSaved, d.isModified))
    d = buscar_doc(app)
    if d:
        root = diseno(d).rootComponent
        log('%s ya existe: %d componentes en la raiz' % (d.name, root.occurrences.count))
    else:
        log('%s no esta abierto' % DOC)


def carpeta_raiz(app):
    hub = app.data.activeHub
    for i in range(hub.dataProjects.count):
        p = hub.dataProjects.item(i)
        if p.name == 'Default Project':
            return p.rootFolder
    raise Exception('No encontre Default Project')


def paso_abrir(app):
    d = buscar_doc(app)
    if d:
        log('%s ya estaba abierto' % d.name)
        return
    carpeta = carpeta_raiz(app)
    hallados = [carpeta.dataFiles.item(i) for i in range(carpeta.dataFiles.count)
                if carpeta.dataFiles.item(i).name == DOC]
    if len(hallados) != 1:
        raise Exception('Hay %d archivos llamados %s en Default Project' % (len(hallados), DOC))
    d = app.documents.open(hallados[0], True)
    log('abierto %s (version %d de %d)' % (d.name, d.dataFile.versionNumber, d.dataFile.latestVersionNumber))


def paso_crear(app):
    if buscar_doc(app):
        raise Exception('Ya hay un documento abierto con ese nombre')
    carpeta = carpeta_raiz(app)
    for i in range(carpeta.dataFiles.count):
        if carpeta.dataFiles.item(i).name == DOC:
            raise Exception('Ya existe un archivo con ese nombre en Default Project: abrirlo en vez de crear otro')
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = diseno(doc)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    des.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    ok = doc.saveAs(DOC, carpeta, DESCRIPCION, '')
    log('saveAs: %s -> %s' % (ok, doc.name))


def paso_construir(app, doc):
    g = geometria()
    root = diseno(doc).rootComponent
    if root.occurrences.count:
        raise Exception('El documento ya tiene %d componentes: no construyo encima' % root.occurrences.count)
    for nombre, solido in g.piezas():
        meter(root, nombre, [(nombre, tb(solido, nombre))])
        log('pieza %s' % nombre)
    pant = g.pantalla()
    meter(root, REFERENCIAS[0], [(n, tb(pant[n], n)) for n in sorted(pant)])
    clav = dict(g.clavijas())
    clav.update(g.clavijas_en_angulo())
    meter(root, REFERENCIAS[1], [(n, tb(clav[n], n)) for n in sorted(clav)])
    meter(root, REFERENCIAS[2], [('tubo %.1f' % g.TUBO, tb(g.tubo(), 'tubo'))])
    torn = g.tornilleria()
    meter(root, REFERENCIAS[3], [(n, tb(torn[n], n)) for n in sorted(torn)])
    log('referencias listas')
    meter(root, COMP_PLACA, [(nombre, tb(solido, nombre)) for _, nombre, solido in g.placa()])
    log('placa de impresion lista: %d cuerpos' % len(g.placa()))
    _, nombre, solido = g.barra()
    meter(root, COMP_BARRA, [(nombre, tb(solido, nombre))])
    log('barra de prueba lista')
    log('componentes en la raiz: %d' % root.occurrences.count)


def revisar_barra(g, root):
    """Fallas de la barra: un solo solido, volumen, caja, apoyo y choques puesta sobre la pantalla."""
    _, nombre, solido = g.barra()
    b = cuerpo(componente(root, COMP_BARRA), nombre)
    vol, est = b.volume * 1000.0, g.volumen(solido, 0.5)
    mn, mx = b.boundingBox.minPoint.asArray(), b.boundingBox.maxPoint.asArray()
    caja = tuple(round((mx[i] - mn[i]) * 10.0, 2) for i in range(3))
    calc = g.caja_de(solido)
    ok = (b.isSolid and b.lumps.count == 1 and abs(vol - est) <= 0.04 * est and abs(mn[2]) < 1e-4
          and all(abs(caja[i] - calc[i]) <= 0.05 for i in range(3)))
    fallas = 0 if ok else 1
    log('%s %s: lumps=%d volumen %.0f mm3 (calculado %.0f) caja %s (calculada %s) apoya en Z %.3f'
        % ('ok   ' if ok else 'FALLA', nombre, b.lumps.count, vol, est, caja, calc, mn[2] * 10.0))
    puesta = tb(g.barra_prueba(), 'barra puesta')
    refs = componente(root, REFERENCIAS[0])
    for i in range(refs.bRepBodies.count):
        r = refs.bRepBodies.item(i)
        v = cruce(puesta, r)
        ok = (not isinstance(v, str)) and v < 0.5
        fallas += 0 if ok else 1
        log('%s barra puesta contra %s: %s mm3' % ('ok   ' if ok else 'FALLA', r.name, v))
    control = cruce(movido(puesta, g.traslado((0.0, 0.0, -5.0))), cuerpo(refs, 'orejas'))
    ok = (not isinstance(control, str)) and control > 100.0
    log('%s control: la barra metida 5 mm en las orejas debe chocar y da %s mm3' % ('ok   ' if ok else 'FALLA', control))
    return fallas + (0 if ok else 1)


def stl(em, b, archivo):
    ruta = '%s/stl/%s.stl' % (SALIDA, archivo)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    op = em.createSTLExportOptions(b, ruta)
    op.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    op.isBinaryFormat = True
    op.sendToPrintUtility = False
    ok = em.execute(op)
    log('STL %s: %s, %d bytes' % (archivo, ok, os.path.getsize(ruta) if os.path.exists(ruta) else -1))


def paso_barra(app, doc):
    g = geometria()
    des = diseno(doc)
    root = des.rootComponent
    if componente(root, COMP_BARRA):
        raise Exception('El documento ya tiene %s' % COMP_BARRA)
    if componente(root, COMP_PLACA) is None:
        raise Exception('El documento no esta construido')
    archivo, nombre, solido = g.barra()
    meter(root, COMP_BARRA, [(nombre, tb(solido, nombre))])
    fallas = revisar_barra(g, root)
    log('fallas: %d' % fallas)
    if fallas:
        raise Exception('%d revisiones de la barra fallaron' % fallas)
    stl(des.exportManager, cuerpo(componente(root, COMP_BARRA), nombre), archivo)


def paso_verificar(app, doc):
    g = geometria()
    root = diseno(doc).rootComponent
    fallas = 0
    piezas = {}
    for nombre, solido in g.piezas():
        b = cuerpo(componente(root, nombre), nombre)
        piezas[nombre] = b
        vol = b.volume * 1000.0
        est = g.volumen(solido, 1.0)
        bb = b.boundingBox
        caja = tuple(round((bb.maxPoint.asArray()[i] - bb.minPoint.asArray()[i]) * 10.0, 2) for i in range(3))
        calc = g.caja_de(solido)
        ok = (b.isSolid and b.lumps.count == 1 and abs(vol - est) <= 0.04 * est
              and all(abs(caja[i] - calc[i]) <= 0.05 for i in range(3)))
        fallas += 0 if ok else 1
        log('%s %s: solido=%s lumps=%d volumen %.0f mm3 (calculado %.0f) caja %s (calculada %s)'
            % ('ok   ' if ok else 'FALLA', nombre, b.isSolid, b.lumps.count, vol, est, caja, g.caja_de(solido)))
    placa = componente(root, COMP_PLACA)
    for _, nombre, solido in g.placa():
        b = cuerpo(placa, nombre)
        z0 = b.boundingBox.minPoint.z * 10.0
        ok = b.isSolid and b.lumps.count == 1 and abs(z0) < 1e-3
        fallas += 0 if ok else 1
        log('%s placa %s: lumps=%d, apoya en Z %.3f, volumen %.0f mm3' % ('ok   ' if ok else 'FALLA', nombre, b.lumps.count, z0, b.volume * 1000.0))
    refs = {}
    for nombre in REFERENCIAS:
        c = componente(root, nombre)
        for i in range(c.bRepBodies.count):
            refs[c.bRepBodies.item(i).name] = c.bRepBodies.item(i)
    nombres = [n for n, _ in g.piezas()]
    pares = []
    for i, a in enumerate(nombres):
        for b in nombres[i + 1:]:
            pares.append((a, piezas[a], b, piezas[b]))
        for r in sorted(refs):
            if r.startswith('tubo'):
                continue
            pares.append((a, piezas[a], r, refs[r]))
    for a, ca, b, cb in pares:
        v = cruce(ca, cb)
        ok = (not isinstance(v, str)) and v < 0.5
        fallas += 0 if ok else 1
        if not ok or v > 0.0:
            log('%s choque %s contra %s: %s mm3' % ('ok   ' if ok else 'FALLA', a, b, v if isinstance(v, str) else '%.2f' % v))
    log('pares revisados en pose nominal: %d' % len(pares))
    marco, esl = piezas[nombres[0]], piezas[nombres[1]]
    mor, tap = piezas[nombres[2]], piezas[nombres[3]]
    control = cruce(marco, movido(esl, g.traslado((0.0, 0.0, -5.0))))
    ok = (not isinstance(control, str)) and control > 1000.0
    fallas += 0 if ok else 1
    log('%s control: el eslabon metido 5 mm en el marco debe chocar y da %s mm3' % ('ok   ' if ok else 'FALLA', control))
    for rho in (-16.0, 16.0, 90.0):
        v = cruce(marco, movido(esl, g.pose_nivel(rho)))
        ok = (not isinstance(v, str)) and v < 0.5
        fallas += 0 if ok else 1
        log('%s nivel %+.0f: marco contra eslabon %s' % ('ok   ' if ok else 'FALLA', rho, v))
    for th in (-60.0, -40.0, -20.0, 20.0, 40.0, 60.0):
        T = g.pose_bisagra(th)
        v1, v2 = cruce(esl, movido(mor, T)), cruce(esl, movido(tap, T))
        v3, v4 = cruce(marco, movido(mor, T)), cruce(marco, movido(tap, T))
        ok = all((not isinstance(v, str)) and v < 0.5 for v in (v1, v2, v3, v4))
        fallas += 0 if ok else 1
        log('%s bisagra %+.0f: eslabon contra mordaza %s y tapa %s; marco contra mordaza %s y tapa %s'
            % ('ok   ' if ok else 'FALLA', th, v1, v2, v3, v4))
    if componente(root, COMP_BARRA):
        fallas += revisar_barra(g, root)
    log('fallas: %d' % fallas)
    if fallas:
        raise Exception('%d revisiones fallaron' % fallas)


def paso_exportar(app, doc):
    g = geometria()
    des = diseno(doc)
    root = des.rootComponent
    em = des.exportManager
    placa = componente(root, COMP_PLACA)
    for archivo, nombre, _ in g.placa():
        stl(em, cuerpo(placa, nombre), archivo)
    if componente(root, COMP_BARRA):
        archivo, nombre, _ = g.barra()
        stl(em, cuerpo(componente(root, COMP_BARRA), nombre), archivo)
    ruta = SALIDA + '/soporte_pantalla.step'
    sueltas = [root.occurrences.item(i) for i in range(root.occurrences.count)
               if root.occurrences.item(i).component.name in (COMP_PLACA, COMP_BARRA)]
    for occ in sueltas:                      # el STEP solo lleva lo visible: va el conjunto, sin lo orientado
        occ.isLightBulbOn = False
    try:
        ok = em.execute(em.createSTEPExportOptions(ruta, root))
    finally:
        for occ in sueltas:
            occ.isLightBulbOn = True
    log('STEP: %s, %d bytes' % (ok, os.path.getsize(ruta) if os.path.exists(ruta) else -1))
    try:
        ruta = SALIDA + '/placa_impresion.3mf'
        op = em.createC3MFExportOptions(placa, ruta)
        op.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        op.sendToPrintUtility = False
        ok = em.execute(op)
        log('3MF: %s, %d bytes' % (ok, os.path.getsize(ruta) if os.path.exists(ruta) else -1))
    except Exception as e:
        log('3MF no se pudo exportar: %s' % e)


def paso_guardar(app, doc):
    antes = doc.dataFile.versionNumber if doc.dataFile else None
    ok = doc.save(NOTA)
    log('save: %s (version antes: %s)' % (ok, antes))


def run(_context):
    app = adsk.core.Application.get()
    previo = app.activeDocument
    try:
        log('--- inicio')
        if PASO == 'sondear':
            paso_sondear(app)
        elif PASO == 'crear':
            paso_crear(app)
        elif PASO == 'abrir':
            paso_abrir(app)
        else:
            doc = buscar_doc(app)
            if doc is None:
                raise Exception('%s no esta abierto' % DOC)
            if app.activeDocument is None or app.activeDocument.name != doc.name:
                doc.activate()
            {'construir': paso_construir, 'barra': paso_barra, 'verificar': paso_verificar,
             'exportar': paso_exportar, 'guardar': paso_guardar}[PASO](app, doc)
        log('LISTO (%.1f s)' % (time.time() - _t0))
    except Exception:
        log('ERROR ' + traceback.format_exc())
        raise
    finally:
        try:
            if previo is not None and previo.isValid and app.activeDocument is not None \
                    and app.activeDocument.name != previo.name:
                previo.activate()
        except Exception:
            pass
