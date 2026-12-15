"""Revisa la geometria del soporte sin CAD: holguras, pasos de la bisagra, junta de nivel,
choques al mover los ajustes, volumenes y largos de tornillo.

    python3 revisar.py            # todo (un par de minutos)
    python3 revisar.py --rapido   # rejilla mas gruesa

Todo lo que sale de aqui es CALCULADO sobre la geometria de geometria.py. Los choques y los
volumenes se cuentan en una rejilla de puntos, asi que son aproximados: sirven para encontrar
errores antes de modelar, no sustituyen la revision en Fusion ni una prueba con las piezas.
Sale con 1 si alguna revision falla.
"""

import sys
import time

import geometria as g

RAPIDO = '--rapido' in sys.argv
PASO = 1.5 if RAPIDO else 0.75
fallas = []


def linea(ok, texto):
    print(('  ok    ' if ok else '  FALLA ') + texto)
    if not ok:
        fallas.append(texto)


def titulo(t):
    print('\n' + t)


t0 = time.time()
marco = g.marco()
eslabon = g.eslabon()
mordaza = g.mordaza()
tapa = g.tapa()
pant = g.pantalla()
clav = g.clavijas()
tubo = g.tubo()

titulo('1. Marco contra la pantalla (pose fija)')
for nombre in ('cuerpo', 'pcb', 'hdmi', 'clema', 'conector_flex', 'flex', 'tornillos_pcb'):
    c = g.cruce(marco, pant[nombre], PASO, holgura=1.5)
    linea(c == 0.0, 'marco a mas de 1.5 mm de %s (puntos a menos: %.1f mm3)' % (nombre, c))
c = g.cruce(marco, pant['corriente'], PASO, holgura=3.0)
linea(c == 0.0, 'marco a mas de 3 mm del conector de corriente, que sobresale del plano del marco (%.1f mm3)' % c)
for nombre in ('clavija_hdmi', 'clavija_corriente'):
    c = g.cruce(marco, clav[nombre], PASO, holgura=1.0)
    linea(c == 0.0, 'marco a mas de 1 mm de la %s (%.1f mm3)' % (nombre.replace('_', ' '), c))
c = g.cruce(marco, pant['orejas'], PASO)
linea(c == 0.0, 'los postes no entran en las orejas (%.1f mm3)' % c)
linea(g.W_F - g.HDMI[4] >= 1.5, 'plano frontal del marco %.2f, tope del HDMI %.2f: %.2f mm libres'
      % (g.W_F, g.HDMI[4], g.W_F - g.HDMI[4]))
linea(g.OREJA_U - g.POSTE_R >= g.OREJA_U0 + 0.5, 'el poste (hasta u %.2f) no pisa el costado del cuerpo (u %.2f)'
      % (g.OREJA_U - g.POSTE_R, g.OREJA_U0))
if g.PROTECTOR:
    linea(g.FLEX_ANCHO[2] - g.PROT_V_INT >= 3.0, 'labio protector a %.2f mm por debajo del flex'
          % (g.FLEX_ANCHO[2] - g.PROT_V_INT))
    linea(g.PROT_U0 <= g.FLEX_ANCHO[0] - 3.0 and g.PROT_U1 >= g.FLEX_ANCHO[1] + 3.0,
          'el labio cubre el flex a lo ancho (labio %.1f..%.1f, flex %.2f..%.2f)'
          % (g.PROT_U0, g.PROT_U1, g.FLEX_ANCHO[0], g.FLEX_ANCHO[1]))

titulo('2. Bisagra: pasos de 10 grados con los barrenos en vernier')
pasos = []
for th in range(-int(g.BISAGRA_MAX), int(g.BISAGRA_MAX) + 1, 10):
    par = g.indice_para(float(th))
    pasos.append((th, par))
    linea(par is not None, 'bisagra %+4d: barreno del eslabon %+5.0f con barreno de la oreja %+5.0f'
          % ((th,) + (par if par else (float('nan'), float('nan')))))
sep = 2.0 * g.IDX_R * 0.2588190451
linea(sep - g.M5_JUSTO >= 2.5, 'pared entre barrenos de indice vecinos de la oreja: %.2f mm' % (sep - g.M5_JUSTO))

titulo('3. Junta de nivel: cualquier angulo se alcanza')
libres = []
for rho in range(0, 360):
    alcanzable = False
    for k in range(g.ESP_N):
        d = abs((rho - 360.0 * k / g.ESP_N + 180.0) % 360.0 - 180.0)
        if d <= g.RANURA_SEMI:
            alcanzable = True
    if not alcanzable:
        libres.append(rho)
linea(not libres, 'ranuras de +-%.0f grados y cajas cada %.0f: angulos sin cubrir %s'
      % (g.RANURA_SEMI, 360.0 / g.ESP_N, libres if libres else 'ninguno'))
v_ranura = g.ESP_R * 0.2756373558 + g.M5_PASO / 2.0     # sen(16 grados)
linea(g.ESL_E / 2.0 - v_ranura >= 3.0, 'pared de la ranura al canto de la cabeza: %.2f mm' % (g.ESL_E / 2.0 - v_ranura))
sep_caja = 2.0 * g.ESP_R * 0.2588190451 - 2.0 * g.M5_HEX / 3.0 ** 0.5
linea(sep_caja >= 3.0, 'pared entre cajas hexagonales vecinas: %.2f mm' % sep_caja)

titulo('4. Choques al mover los ajustes (nivel, bisagra)')
fijo = [('marco', marco)] + [(n, pant[n]) for n in ('cuerpo', 'pcb', 'hdmi', 'corriente', 'clema', 'flex')]
limite_tubo = {}
for rho in (0.0, 16.0, 90.0):
    Tn = g.pose_nivel(rho)
    esl = eslabon.mover(Tn)
    c = g.cruce(marco, esl, PASO)
    linea(c == 0.0, 'nivel %3.0f: eslabon contra marco %.1f mm3' % (rho, c))
    for th in range(-60, 61, 10):
        T = g.componer(Tn, g.pose_bisagra(float(th)))
        mor, tap, tub = mordaza.mover(T), tapa.mover(T), tubo.mover(T)
        if th % 20 == 0:
            ce = g.cruce(esl, mor, PASO) + g.cruce(esl, tap, PASO)
            linea(ce == 0.0, 'nivel %3.0f, bisagra %+3d: eslabon contra abrazadera %.1f mm3' % (rho, th, ce))
            ca = sum(g.cruce(s, mor, PASO) + g.cruce(s, tap, PASO) for _, s in fijo)
            linea(ca == 0.0, 'nivel %3.0f, bisagra %+3d: abrazadera contra marco y pantalla %.1f mm3' % (rho, th, ca))
        ct = sum(g.cruce(s, tub, 1.5) for _, s in fijo)
        if ct > 0.0:
            limite_tubo.setdefault(rho, []).append(th)
for rho in sorted(limite_tubo):
    print('  nota  nivel %3.0f: el tubo toca el marco o la pantalla con la bisagra en %s' % (rho, limite_tubo[rho]))
for rho in (0.0, 16.0, 90.0):
    libres_th = [th for th in range(-60, 61, 10) if th not in limite_tubo.get(rho, [])]
    linea(all(abs(th) in [abs(x) for x in libres_th] for th in (0, 10, 20, 30)),
          'nivel %3.0f: bisagra libre de tubo al menos en +-30 (libres: %s)' % (rho, libres_th))

titulo('5. Largo de los tornillos (lo que sobresale de la tuerca)')
pila = g.OREJA_E + (g.W_B - g.W_OREJA) + g.M5_RONDANA_H + g.M5_TUERCA_H
linea(35.0 - pila >= 1.0, 'orejas, M5 x 35: pila %.2f, sobresale %.2f' % (pila, 35.0 - pila))
pila = g.ESL_E + g.M5_RONDANA_H + g.M5_TUERCA_H   # la rondana de la cabeza va fuera del largo
linea(35.0 - pila >= 1.0, 'bisagra, M5 x 35: pila %.2f, sobresale %.2f' % (pila, 35.0 - pila))
pila = (g.MARCO_E - g.ESP_CAJA_H) + g.CAB_E + g.M5_RONDANA_H + g.M5_TUERCA_H
linea(25.0 - pila >= 1.0, 'esparragos, M5 x 25: pila %.2f, sobresale %.2f' % (pila, 25.0 - pila))
pila = 2.0 * g.MORD_E + 2.0 * g.ABR_HUELGO + g.M5_RONDANA_H + g.M5_TUERCA_H
linea(50.0 - pila >= 1.0, 'abrazadera, M5 x 50: pila %.2f, sobresale %.2f' % (pila, 50.0 - pila))
linea(g.W_OREJA - g.OREJA_E - g.M5_CABEZA_H > 0.0, 'la cabeza del tornillo de la oreja queda %.2f mm detras del frente'
      % (g.W_OREJA - g.OREJA_E - g.M5_CABEZA_H))

titulo('6. Abrazadera')
for d in (25.4, 22.2):
    r = g.radio_taladro(d)
    pared = g.ABR_TORN - g.M5_PASO / 2.0 - r
    corona = g.MORD_E + g.ABR_HUELGO - r
    linea(pared >= 1.5 and corona >= 6.5, 'tubo %.1f: asiento de %.1f de diametro, pared al tornillo %.2f, corona %.2f'
          % (d, 2.0 * r, pared, corona))
linea(g.Z_P - g.MORD_W - g.OJO_R >= 2.0, 'el ojo del eslabon libra el cuerpo de la abrazadera por %.2f mm'
      % (g.Z_P - g.MORD_W - g.OJO_R))
linea(g.L_H - g.CAB_E - g.OREJA_R >= 1.0, 'la oreja de la mordaza libra la cabeza del eslabon por %.2f mm'
      % (g.L_H - g.CAB_E - g.OREJA_R))

titulo('7. Tornilleria contra las piezas (cabezas, rondanas y tuercas asientan sin encajarse)')
piezas = (('marco', marco), ('eslabon', eslabon), ('mordaza', mordaza), ('tapa', tapa))
torn = g.tornilleria()
for grupo in ('orejas', 'esparragos', 'bisagra', 'abrazadera'):
    c = sum(g.cruce(torn[grupo], s, 0.5) for _, s in piezas)
    linea(c == 0.0, 'pose nominal: tornillos de %s contra las cuatro piezas %.1f mm3' % (grupo, c))
c = sum(g.cruce(torn['orejas'], pant[n], 0.5) for n in ('cuerpo', 'pcb', 'orejas'))
linea(c == 0.0, 'tornillos de las orejas contra la pantalla %.1f mm3' % c)
c = sum(g.cruce(torn[grupo], torn[otro], 0.5) for grupo, otro in
        (('orejas', 'esparragos'), ('esparragos', 'bisagra'), ('bisagra', 'abrazadera'), ('orejas', 'bisagra')))
linea(c == 0.0, 'los grupos de tornillos no se estorban entre si %.1f mm3' % c)
for rho in (-16.0, 16.0):
    c = g.cruce(torn['esparragos'], eslabon.mover(g.pose_nivel(rho)), 0.5)
    linea(c == 0.0, 'nivel %+3.0f: esparragos, rondanas y tuercas contra el eslabon %.1f mm3' % (rho, c))
for th in range(-60, 61, 10):
    par = g.indice_para(float(th))
    if par is None:
        continue
    tb = g.tornilleria(idx_grados=par[0])['bisagra']
    T = g.pose_bisagra(float(th))
    c = g.cruce(tb, mordaza.mover(T), 0.5) + g.cruce(tb, tapa.mover(T), 0.5) + g.cruce(tb, eslabon, 0.5)
    linea(c == 0.0, 'bisagra %+3d: tornillos de pivote e indice contra eslabon y abrazadera %.1f mm3' % (th, c))

titulo('8. Volumen, peso y tamano para imprimir')
DENS = (('PETG', 1.27), ('ASA', 1.07))
total = 0.0
for nombre, s, paso in (('marco', marco, 1.0), ('eslabon', eslabon, 0.75), ('mordaza con oreja', mordaza, 0.75),
                        ('tapa', tapa, 0.75)):
    vol = g.volumen(s, paso * (2.0 if RAPIDO else 1.0)) / 1000.0
    total += vol
    print('  %-18s %6.1f cm3 macizo   caja %s mm   %s' % (
        nombre, vol, g.caja_de(s), '  '.join('%s %.0f g' % (n, vol * d) for n, d in DENS)))
print('  %-18s %6.1f cm3 macizo. Impreso con relleno pesa menos (ese dato sale del laminador).' % ('total', total))
linea(max(g.caja_de(marco)[:2]) <= 250.0, 'el marco cabe en una cama de 256 mm (%.1f x %.1f); no cabe en una de 180'
      % g.caja_de(marco)[:2])

print('\n%d fallas. %.0f s.' % (len(fallas), time.time() - t0))
for f in fallas:
    print('  FALLA ' + f)
sys.exit(1 if fallas else 0)
