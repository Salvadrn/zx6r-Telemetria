"""Revisa la geometria del soporte sin CAD: holguras, pasos de la bisagra, junta de nivel,
choques al mover los ajustes, tornilleria, volumenes y largos de tornillo.

    python3 revisar.py            # todo (menos de un minuto)
    python3 revisar.py --rapido   # rejilla mas gruesa

Todo lo que sale de aqui es CALCULADO sobre la geometria de geometria.py. Los choques y los
volumenes se cuentan en una rejilla de puntos, asi que son aproximados: sirven para encontrar
errores antes de modelar, no sustituyen la revision en Fusion ni una prueba con las piezas.
Sale con 1 si alguna revision falla. Las lineas "nota" son limites de uso, no fallas.
"""

import math
import sys
import time

import geometria as g

RAPIDO = '--rapido' in sys.argv
PASO = 1.5 if RAPIDO else 0.75
NIVELES = (-16.0, 0.0, 16.0, 90.0)
BISAGRA = list(range(-60, 61, 10))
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
acod = g.clavijas_en_angulo()
tubo = g.tubo()

titulo('1. Marco contra la pantalla (pose fija)')
for nombre in ('cuerpo', 'pcb', 'hdmi', 'clema', 'conector_flex', 'flex', 'tornillos_pcb'):
    c = g.cruce(marco, pant[nombre], PASO, holgura=1.5)
    linea(c == 0.0, 'marco a mas de 1.5 mm de %s (puntos a menos: %.1f mm3)' % (nombre, c))
c = g.cruce(marco, pant['corriente'], PASO, holgura=3.0)
linea(c == 0.0, 'marco a mas de 3 mm del conector de corriente, que sobresale del plano del marco (%.1f mm3)' % c)
for nombre in ('clavija_hdmi', 'clavija_corriente'):
    c = g.cruce(marco, clav[nombre], PASO, holgura=1.0)
    linea(c == 0.0, 'marco a mas de 1 mm de la %s recta (%.1f mm3)' % (nombre.replace('_', ' '), c))
for nombre in sorted(acod):
    c = g.cruce(marco, acod[nombre], PASO, holgura=0.5)
    linea(c == 0.0, 'marco a mas de 0.5 mm del %s (%.1f mm3)' % (nombre.replace('_', ' '), c))
c = g.cruce(marco, pant['orejas'], PASO)
linea(c == 0.0, 'los postes no entran en las orejas (%.1f mm3)' % c)
linea(g.W_F - g.HDMI[4] >= 1.5, 'plano frontal del marco %.2f, tope del HDMI %.2f: %.2f mm libres'
      % (g.W_F, g.HDMI[4], g.W_F - g.HDMI[4]))
linea(g.POSTE_R - g.OREJA_PASO / 2.0 >= 2.5, 'pared del poste alrededor del barreno de %.1f: %.2f mm'
      % (g.OREJA_PASO, g.POSTE_R - g.OREJA_PASO / 2.0))
adaptador = 2.0 * (g.OREJA_V - g.POSTE_R - (g.HDMI[2] + g.HDMI[3]) / 2.0)
linea(adaptador >= 23.0, 'un adaptador HDMI en angulo que salga hacia -u cabe si mide menos de %.1f mm de ancho '
      '(la posicion del HDMI es estimada, +-0.5)' % adaptador)
if g.PROTECTOR:
    linea(g.FLEX_ANCHO[2] - g.PROT_V_INT >= 3.0, 'labio protector a %.2f mm por debajo del flex'
          % (g.FLEX_ANCHO[2] - g.PROT_V_INT))
    linea(g.PROT_U0 <= g.FLEX_ANCHO[0] - 3.0 and g.PROT_U1 >= g.FLEX_ANCHO[1] + 3.0,
          'el labio cubre el flex a lo ancho (labio %.1f..%.1f, flex %.2f..%.2f)'
          % (g.PROT_U0, g.PROT_U1, g.FLEX_ANCHO[0], g.FLEX_ANCHO[1]))

titulo('2. Bisagra: pasos de 10 grados con los barrenos en vernier')
for th in range(-int(g.BISAGRA_MAX), int(g.BISAGRA_MAX) + 1, 10):
    par = g.indice_para(float(th))
    linea(par is not None, 'bisagra %+4d: barreno del eslabon %+5.0f con barreno de la oreja %+5.0f'
          % ((th,) + (par if par else (float('nan'), float('nan')))))
sep = 2.0 * g.IDX_R * math.sin(math.radians(15.0))
linea(sep - g.M5_JUSTO >= 2.5, 'pared entre barrenos de indice vecinos de la oreja: %.2f mm' % (sep - g.M5_JUSTO))
linea(g.OREJA_R - g.IDX_R - g.M5_JUSTO / 2.0 >= 3.0, 'pared de los barrenos de indice al canto de la oreja: %.2f mm'
      % (g.OREJA_R - g.IDX_R - g.M5_JUSTO / 2.0))

titulo('3. Junta de nivel')
libres = []
fijos = []
for rho in range(0, 360):
    if not any(abs((rho - 360.0 * k / g.ESP_N + 180.0) % 360.0 - 180.0) <= g.RANURA_SEMI for k in range(g.ESP_N)):
        libres.append(rho)
    if any(abs((rho - e + 90.0) % 180.0 - 90.0) <= g.RANURA_SEMI for e in g.ESP_FIJOS):
        fijos.append(rho)
linea(not libres, 'con las doce cajas se alcanza cualquier angulo (sin cubrir: %s)' % (libres if libres else 'ninguno'))
print('  nota  con los 4 esparragos fijos y la pantalla puesta: 0 y 90 grados, cada uno +-%.0f (%d de 360 grados)'
      % (g.RANURA_SEMI, len(fijos)))
v_ranura = g.ESP_R * math.sin(math.radians(g.RANURA_SEMI)) + g.M5_PASO / 2.0
linea(g.ESL_E / 2.0 - v_ranura >= 3.0, 'pared de la ranura al canto de la cabeza: %.2f mm' % (g.ESL_E / 2.0 - v_ranura))
sep_caja = 2.0 * g.ESP_R * math.sin(math.radians(15.0)) - 2.0 * g.ESP_CAJA_HEX / math.sqrt(3.0)
linea(sep_caja >= 3.0, 'pared entre cajas hexagonales vecinas: %.2f mm' % sep_caja)
linea(g.CUBO_R - g.ESP_R - g.ESP_CAJA_HEX / math.sqrt(3.0) >= 3.0, 'pared de la caja al canto del cubo: %.2f mm'
      % (g.CUBO_R - g.ESP_R - g.ESP_CAJA_HEX / math.sqrt(3.0)))
linea(g.CAB_U - g.ESP_R - g.M5_ANCHA_R >= 0.0, 'la rondana ancha cabe en la cabeza del eslabon a lo largo (%.2f mm)'
      % (g.CAB_U - g.ESP_R - g.M5_ANCHA_R))
u_min = g.ESP_R * math.cos(math.radians(g.RANURA_SEMI)) - g.M5_ANCHA_R
linea(u_min - (g.OJO_BASE_U + g.OJO_FILETE) >= 0.3, 'la rondana ancha asienta fuera del filete del ojo (%.2f mm)'
      % (u_min - (g.OJO_BASE_U + g.OJO_FILETE)))

titulo('4. Choques al mover los ajustes (nivel, bisagra)')
estructura = [('marco', marco)] + [(n, pant[n]) for n in ('cuerpo', 'pcb', 'hdmi', 'corriente', 'clema', 'flex')]
estructura.append(('tornillos de las orejas', g.tornilleria()['orejas']))
cables = [('clavija HDMI recta', clav['clavija_hdmi']), ('clavija de corriente recta', clav['clavija_corriente'])]
angulo = [(n, acod[n]) for n in sorted(acod)]
for rho in NIVELES:
    Tn = g.pose_nivel(rho)
    esl = eslabon.mover(Tn)
    c = g.cruce(marco, esl, PASO)
    linea(c == 0.0, 'nivel %+3.0f: eslabon contra marco %.1f mm3' % (rho, c))
    libre_e, libre_c, libre_a = [], [], []
    for th in BISAGRA:
        T = g.componer(Tn, g.pose_bisagra(float(th)))
        movil = [mordaza.mover(T), tapa.mover(T), tubo.mover(T)]
        if th % 20 == 0:
            ce = g.cruce(esl, movil[0], PASO) + g.cruce(esl, movil[1], PASO)
            linea(ce == 0.0, 'nivel %+3.0f, bisagra %+3d: eslabon contra abrazadera %.1f mm3' % (rho, th, ce))
        if sum(g.cruce(s, m, 1.5) for _, s in estructura for m in movil) == 0.0:
            libre_e.append(th)
            if sum(g.cruce(s, m, 1.5) for _, s in cables for m in movil) == 0.0:
                libre_c.append(th)
            if sum(g.cruce(s, m, 1.5) for _, s in angulo for m in movil + [esl]) == 0.0:
                libre_a.append(th)
    pide = 40 if rho in (0.0, 90.0) else 20
    linea(all(th in libre_e for th in BISAGRA if abs(th) <= pide),
          'nivel %+3.0f: tubo y abrazadera libran marco, pantalla y tornillos con la bisagra en +-%d (libres: %s)'
          % (rho, pide, libre_e))
    print('  nota  nivel %+3.0f: con clavijas RECTAS de HDMI y corriente la bisagra queda libre solo en %s'
          % (rho, libre_c))
    print('  nota  nivel %+3.0f: con adaptador HDMI en angulo y barril acodado queda libre en %s' % (rho, libre_a))

titulo('5. Largo de los tornillos (lo que sobresale de la tuerca; minimo 1.6 mm, dos hilos)')
pilas = (('orejas', g.LARGO_OREJA, g.OREJA_E + (g.W_B - g.W_OREJA) + g.M5_RONDANA_H + g.M5_TUERCA_H),
         ('bisagra', g.LARGO_BISAGRA, g.M5_ANCHA_H + g.ESL_E + g.M5_ANCHA_H + g.M5_TUERCA_H),
         ('esparragos', g.ESP_LARGO, (g.MARCO_E - g.ESP_CAJA_H) + g.CAB_E + g.M5_ANCHA_H + g.M5_TUERCA_H),
         ('abrazadera', g.LARGO_ABRAZADERA, g.M5_ANCHA_H + 2.0 * g.MORD_E + 2.0 * g.ABR_HUELGO + g.M5_ANCHA_H + g.M5_TUERCA_H))
for nombre, largo, pila in pilas:
    minimo = 3.0 if nombre == 'abrazadera' else 1.6     # la abrazadera guarda reserva para hule mas grueso
    linea(largo - pila >= minimo - 1e-9, '%s, M5 x %.0f: pila %.2f, sobresale %.2f' % (nombre, largo, pila, largo - pila))
linea(g.W_OREJA - g.OREJA_E - g.M5_CABEZA_H > 1.0, 'la cabeza del tornillo de la oreja queda %.2f mm detras del frente'
      % (g.W_OREJA - g.OREJA_E - g.M5_CABEZA_H))
linea(g.OREJA_U - g.M5_CABEZA_R - g.OREJA_U0 >= 1.5, 'esa cabeza libra el costado de la pantalla por %.2f mm'
      % (g.OREJA_U - g.M5_CABEZA_R - g.OREJA_U0))

titulo('6. Abrazadera')
for d in (25.4, 22.2):
    r = g.radio_taladro(d)
    pared = g.ABR_TORN - g.M5_PASO / 2.0 - r
    corona = g.MORD_E + g.ABR_HUELGO - r
    linea(pared >= 3.0 and corona >= 6.5, 'tubo %.1f: asiento de %.1f de diametro, pared al tornillo %.2f, corona %.2f'
          % (d, 2.0 * r, pared, corona))
linea(g.MORD_W - g.ABR_TORN - g.M5_PASO / 2.0 >= 4.0, 'pared por fuera del tornillo: %.2f mm'
      % (g.MORD_W - g.ABR_TORN - g.M5_PASO / 2.0))
linea(g.MORD_W - g.ABR_TORN - g.M5_ANCHA_R >= 0.0, 'la rondana ancha no sobresale de la abrazadera (%.2f mm)'
      % (g.MORD_W - g.ABR_TORN - g.M5_ANCHA_R))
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
for rho in (-16.0, 16.0, 74.0, 90.0, 106.0):
    te = g.tornilleria(nivel=rho)['esparragos']
    Tn = g.pose_nivel(rho)
    c = g.cruce(te, eslabon.mover(Tn), 0.5) + g.cruce(te, marco, 0.5)
    linea(c == 0.0, 'nivel %+4.0f: los cuatro esparragos con sus rondanas y tuercas contra eslabon y marco %.1f mm3' % (rho, c))
    c = 0.0
    for th in (-60, -40, -20, 0, 20, 40, 60):
        T = g.componer(Tn, g.pose_bisagra(float(th)))
        c += g.cruce(te, mordaza.mover(T), 0.75) + g.cruce(te, tapa.mover(T), 0.75)
    linea(c == 0.0, 'nivel %+4.0f: esparragos contra la abrazadera en toda la bisagra %.1f mm3' % (rho, c))
for th in BISAGRA:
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
for archivo, nombre, s in g.placa():
    linea(abs(s.bb[2][0]) < 1e-6, 'placa: %s apoya en la cama y mide %.1f de alto' % (nombre, s.bb[2][1]))

titulo('9. Barra de prueba')
barra = g.barra_prueba()
for nombre in ('cuerpo', 'pcb', 'hdmi', 'corriente', 'clema', 'conector_flex', 'flex', 'tornillos_pcb'):
    c = g.cruce(barra, pant[nombre], PASO, holgura=1.5)
    linea(c == 0.0, 'barra a mas de 1.5 mm de %s (puntos a menos: %.1f mm3)' % (nombre, c))
c = g.cruce(barra, pant['orejas'], PASO)
linea(c == 0.0, 'los postes de la barra se apoyan en las orejas sin entrar (%.1f mm3)' % c)
distintos, total_p = 0, 0
for su in (-1.0, 1.0):
    for i in range(48):
        for j in range(52):
            for w in (g.W_OREJA + 0.5, g.W_F - 0.5, g.W_F + 0.5, g.W_F + g.BARRA_E - 0.5):
                p = (su * (83.5 + 0.25 * i), 32.5 + 0.25 * j, w)
                total_p += 1
                if marco.contiene(p) != barra.contiene(p):
                    distintos += 1
linea(distintos == 0, 'postes y barrenos de las orejas iguales a los del marco (%d puntos distintos de %d)' % (distintos, total_p))
w = g.W_F - g.BARRA_COSTILLA_H / 2.0
caras = []
for su in (-1.0, 1.0):
    for cara, adentro in ((g.BARRA_CAL / 2.0, -0.01), (g.BARRA_CAL / 2.0 - g.BARRA_COSTILLA_E, 0.01)):
        caras.append(barra.contiene((su * (cara + adentro), 40.0, w)) and not barra.contiene((su * (cara - adentro), 40.0, w)))
linea(all(caras), 'costillas: %.2f mm entre caras de afuera y %.2f entre caras de adentro'
      % (g.BARRA_CAL, g.BARRA_CAL - 2.0 * g.BARRA_COSTILLA_E))
linea(g.BARRA_E - g.ESP_CAJA_H >= 2.0, 'quedan %.1f mm de piso bajo la caja hexagonal' % (g.BARRA_E - g.ESP_CAJA_H))
linea(barra.contiene((0.0, 40.0 + g.ESP_CAJA_HEX / 2.0 + 0.9, g.W_F + 1.0)),
      'la caja hexagonal no rompe el canto de la barra (%.2f mm de pared)' % ((g.VIGA_V1 - g.VIGA_V0 - g.ESP_CAJA_HEX) / 2.0))
holgura = (g.OREJA_PASO - 0.2) + g.OREJA_D - 2.0 * 5.0 - 0.2
medio = g.BARRA_CAL - g.BARRA_COSTILLA_E
print('  nota  los tornillos M5 admiten %.2f mm de error entre barrenos (barreno impreso 0.2 mm mas chico y' % holgura)
print('        +-0.2 del plano ya descontados): hasta %.2f %% de contraccion, o un promedio de vernier de %.2f a %.2f'
      % (100.0 * holgura / (2.0 * g.OREJA_U), medio * (1.0 - holgura / (2.0 * g.OREJA_U)), medio))
archivo, nombre, s = g.barra()
linea(abs(s.bb[2][0]) < 1e-6, 'placa: %s apoya en la cama y mide %.1f de alto' % (nombre, s.bb[2][1]))
fila = max(abs(s2.bb[1][0] - g.PLACA_V) for _, _, s2 in g.placa())
linea(g.PLACA_V - fila - s.bb[1][1] >= 5.0, 'placa: la barra queda a %.1f mm de la fila de piezas' % (g.PLACA_V - fila - s.bb[1][1]))
vol = g.volumen(barra, 0.5) / 1000.0
print('  %-18s %6.1f cm3 macizo   caja %s mm   %s' % (
    'barra de prueba', vol, g.caja_de(barra), '  '.join('%s %.0f g' % (n, vol * d) for n, d in DENS)))

print('\n%d fallas. %.0f s.' % (len(fallas), time.time() - t0))
for f in fallas:
    print('  FALLA ' + f)
sys.exit(1 if fallas else 0)
