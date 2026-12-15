"""Soporte impreso para la pantalla de telemetria: abrazadera a un tubo.

Geometria y revisiones sin CAD (Python puro). El script de Fusion lee de aqui
las mismas piezas, asi que este archivo es la fuente de las medidas.

Marco de trabajo, en mm, con la pantalla vista POR ATRAS:
    u a la derecha, v hacia arriba, w hacia atras (hacia quien la ve por atras).
    w = 0 es la cara frontal de la pantalla. El origen (u, v) es el centro de
    los cuatro barrenos de las orejas.

Cadena de piezas, del tubo a la pantalla:
    tubo -> abrazadera (mordaza con oreja + tapa) -> bisagra -> eslabon
         -> junta de nivel -> marco -> orejas de la pantalla

Tres ajustes:
    1. girar la abrazadera sobre el tubo (continuo, por friccion);
    2. bisagra con eje perpendicular al tubo, en pasos de 10 grados
       (un tornillo de pivote y uno de indice, barrenos en vernier);
    3. nivel: el marco gira sobre el eslabon (continuo dentro de +-16 grados
       por ranuras de arco, y cada 30 grados cambiando los esparragos de caja).

Origen de cada dato de la pantalla (Newhaven NHD-7.0-HDMI-HR-RSXP, hoja de
datos rev. 2 del 21-sep-2023, plano de la pagina 4):
    ACOTADO   = cota escrita en el plano.
    ESTIMADO  = medido sobre el dibujo a escala (+-0.5 mm), sin cota.
Nada de esto se ha medido en una pantalla fisica.
"""

import math

# --------------------------------------------------------------------------
# Pantalla
# --------------------------------------------------------------------------
OREJA_U = 179.28 / 2.0      # ACOTADO  179.28 +-0.2 entre barrenos
OREJA_V = 76.2 / 2.0        # ACOTADO  76.2 +-0.2 entre barrenos
OREJA_D = 5.16              # ACOTADO  4 x diametro 5.16
OREJA_U0 = 165.0 / 2.0      # ACOTADO  cuerpo del TFT 165 +-0.3
OREJA_U1 = 189.68 / 2.0     # ACOTADO  189.68 +-0.5 entre puntas de oreja
OREJA_V0 = 26.4             # ACOTADO  52.8 +-0.3 entre orejas
OREJA_V1 = 49.8             # ACOTADO  oreja de 23.4 +-0.3
OREJA_E = 1.2               # ACOTADO  espesor de la oreja
W_OREJA = 12.46             # ACOTADO  cara trasera de la oreja
W_FONDO = 26.1              # ACOTADO  fondo total (punta del conector de corriente)
CUERPO_V = 106.7 / 2.0      # ACOTADO  106.7 +-0.5
PCB_U = 159.0 / 2.0         # ACOTADO  PCB de 159 +-0.3
PCB_V0, PCB_V1 = -22.7, 46.1    # ACOTADO  68.8 +-0.3, a 7.25 del borde superior
W_PCB = 12.2                # ESTIMADO cara trasera del PCB (PCB de 1.6, ACOTADO)

# Conectores y partes altas por atras del PCB (todos ESTIMADOS). Cada uno:
# (u0, u1, v0, v1, w_tope)
HDMI = (-78.8, -71.9, 12.8, 28.1, 20.45)     # receptaculo VERTICAL: la clavija entra por atras
DC = (-61.8, -52.7, -21.9, -11.0, 26.1)      # jack de barril VERTICAL
DC_EJE = (-57.2, -17.65)
CLEMA = (-47.1, -39.9, -21.4, -13.0, 18.6)   # clema de 2 polos (PWM de la luz)
FPC = (14.75, 40.4, -9.4, -2.5, 14.25)       # conector del flex
TORNILLOS_PCB = [(-71.5, 38.1), (71.5, 38.1), (-71.5, -14.7), (71.5, -14.7)]  # ACOTADO 143 x 52.8
W_TORNILLO_PCB = 14.65
# Flex de la pantalla: sale del conector, baja y da la vuelta por el canto inferior.
FLEX_COLA = (17.3, 37.9, -32.8, -9.4)        # (u0, u1, v0, v1)
FLEX_ANCHO = (-27.05, 37.9, -57.8, -32.8)
W_FLEX = (0.6, 14.3)

# Espacio que hay que dejar libre para las clavijas (medidas tipicas, no de un cable en particular)
CLAVIJA_HDMI = (24.0, 14.0, 70.0)   # ancho en v, grueso en u, hasta que w llega
CLAVIJA_DC = (6.5, 60.0)            # radio, hasta que w llega

# --------------------------------------------------------------------------
# Tornilleria (todo M5, inoxidable A2)
# --------------------------------------------------------------------------
M5_PASO = 5.5        # barreno de paso
M5_JUSTO = 5.4       # pivote e indice de la bisagra
M5_CABEZA_R = 4.75   # ISO 7380, cabeza de boton de 9.5
M5_CABEZA_H = 2.75
M5_HEX = 8.0         # entre caras de tuerca y de cabeza hexagonal
M5_HEX_H = 3.5       # altura de la cabeza hexagonal DIN 933
M5_TUERCA_H = 5.0    # DIN 985 de seguridad
M5_RONDANA_R = 5.0   # DIN 125
M5_RONDANA_H = 1.0

# --------------------------------------------------------------------------
# Marco
# --------------------------------------------------------------------------
POSTE_R = 6.5
POSTE_ALTO = 10.0
W_F = W_OREJA + POSTE_ALTO     # 22.46: plano frontal de vigas, pilar y cubo
MARCO_E = 12.0
W_B = W_F + MARCO_E            # 34.46: cara trasera del marco (va sobre la cama)
VIGA_V0, VIGA_V1 = 34.0, 46.0
VIGA_U = OREJA_U + POSTE_R
PILAR_U = 22.0
CUBO_R = 33.0
ESP_R = 25.0                   # radio de los esparragos de la junta de nivel
ESP_N = 12                     # cajas hexagonales cada 30 grados
ESP_CAJA_H = 3.8
PILOTO_R = 6.0                 # punta del cono de centrado
PILOTO_H = 3.0
PILOTO_HOLGURA = 0.3
PROTECTOR = True               # labio que protege el flex del canto inferior
PROT_U0, PROT_U1 = -32.0, 42.0
PROT_V_INT = -62.0             # cara del labio que mira al flex
PROT_E = 3.0
PROT_W0 = 2.0                  # hasta donde llega hacia el frente

# --------------------------------------------------------------------------
# Eslabon
# --------------------------------------------------------------------------
ESL_E = 26.0                   # espesor (direccion del eje de la bisagra)
CAB_U = 32.0                   # media anchura de la cabeza
CAB_E = 9.0                    # espesor de la cabeza en w
RANURA_SEMI = 16.0             # grados a cada lado
L_H = 32.0                     # de la cara trasera del marco al eje de la bisagra
W_P = W_B + L_H                # 66.46
IDX_R = 15.5                   # radio de los barrenos de indice
IDX_ESLABON = (-40.0, 0.0, 40.0)                 # grados, en el eslabon
IDX_OREJA = tuple(30.0 * k for k in range(-3, 4))    # grados, en la oreja de la mordaza
BISAGRA_MAX = 60.0
OJO_R = 8.5
BOSS_R = 6.0
OJO_BASE_U = 14.0             # la rondana del esparrago (u >= 19) asienta en plano
OJO_BASE_W1 = 56.0
OJO_FILETE = 4.0

# --------------------------------------------------------------------------
# Abrazadera
# --------------------------------------------------------------------------
TUBO = 25.4                    # 25.4 (1 in) o 22.2 (7/8 in)
HULE = 1.0                     # tira de hule entre el tubo y la abrazadera
Z_P = 36.0                     # del eje del tubo al eje de la bisagra
W_T = W_P + Z_P                # 102.46
OREJA_R = IDX_R + M5_JUSTO / 2.0 + 3.3   # 21.5
MORD_U = 18.0                  # media anchura sobre el tubo (36 de tubo recto)
MORD_W = 25.0                  # media altura
MORD_E = 19.6                  # espesor de cada mitad
ABR_HUELGO = 1.0               # de cada mitad al plano del eje (2 en total)
ABR_TORN = 18.5                # del eje del tubo a cada tornillo
V_T = ESL_E / 2.0 - (MORD_E + ABR_HUELGO)    # -7.6: el tubo queda abajo del centro


def radio_taladro(tubo=None):
    """Radio del asiento: tubo + hule a cada lado, con 0.2 de apriete."""
    t = TUBO if tubo is None else tubo
    return (t + 2.0 * HULE - 0.2) / 2.0


# --------------------------------------------------------------------------
# Solidos: cajas orientadas, cilindros o conos, y sus combinaciones
# --------------------------------------------------------------------------
def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n)


def _apply(T, p):
    R, t = T
    return (_dot(R[0], p) + t[0], _dot(R[1], p) + t[1], _dot(R[2], p) + t[2])


def _rot(T, d):
    R = T[0]
    return (_dot(R[0], d), _dot(R[1], d), _dot(R[2], d))


IDENT = (((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)), (0.0, 0.0, 0.0))


def giro(eje, punto, grados):
    """Giro de `grados` (mano derecha) sobre la recta que pasa por `punto` con direccion `eje`."""
    x, y, z = _unit(eje)
    c, s = math.cos(math.radians(grados)), math.sin(math.radians(grados))
    C = 1.0 - c
    R = ((c + x * x * C, x * y * C - z * s, x * z * C + y * s),
         (y * x * C + z * s, c + y * y * C, y * z * C - x * s),
         (z * x * C - y * s, z * y * C + x * s, c + z * z * C))
    Rp = (_dot(R[0], punto), _dot(R[1], punto), _dot(R[2], punto))
    return (R, (punto[0] - Rp[0], punto[1] - Rp[1], punto[2] - Rp[2]))


def componer(A, B):
    """Primero B y luego A."""
    RA, tA = A
    RB, tB = B
    cols = [(RB[0][j], RB[1][j], RB[2][j]) for j in range(3)]
    R = tuple(tuple(_dot(RA[i], cols[j]) for j in range(3)) for i in range(3))
    return (R, _apply(A, tB))


class Caja(object):
    """Caja orientada: centro, dos ejes unitarios y los tres largos (el tercero va en e1 x e2)."""
    tipo = 'caja'

    def __init__(self, c, e1, e2, l1, l2, l3):
        self.c = tuple(c)
        self.e1 = _unit(e1)
        self.e2 = _unit(e2)
        self.e3 = _cross(self.e1, self.e2)
        self.l = (float(l1), float(l2), float(l3))
        h = [0.0, 0.0, 0.0]
        for e, largo in zip((self.e1, self.e2, self.e3), self.l):
            for i in range(3):
                h[i] += abs(e[i]) * largo / 2.0
        self.bb = tuple((self.c[i] - h[i], self.c[i] + h[i]) for i in range(3))

    def contiene(self, p):
        d = (p[0] - self.c[0], p[1] - self.c[1], p[2] - self.c[2])
        return (abs(_dot(d, self.e1)) <= self.l[0] / 2.0 and abs(_dot(d, self.e2)) <= self.l[1] / 2.0
                and abs(_dot(d, self.e3)) <= self.l[2] / 2.0)

    def mover(self, T):
        return Caja(_apply(T, self.c), _rot(T, self.e1), _rot(T, self.e2), *self.l)


class Cil(object):
    """Cilindro (r2 = None) o cono truncado entre p1 y p2."""
    tipo = 'cil'

    def __init__(self, p1, p2, r1, r2=None):
        self.p1 = tuple(p1)
        self.p2 = tuple(p2)
        self.r1 = float(r1)
        self.r2 = float(r1 if r2 is None else r2)
        d = (self.p2[0] - self.p1[0], self.p2[1] - self.p1[1], self.p2[2] - self.p1[2])
        self.L = math.sqrt(_dot(d, d))
        self.a = (d[0] / self.L, d[1] / self.L, d[2] / self.L)
        r = max(self.r1, self.r2)
        self.bb = tuple((min(self.p1[i], self.p2[i]) - r * math.sqrt(max(0.0, 1.0 - self.a[i] ** 2)),
                         max(self.p1[i], self.p2[i]) + r * math.sqrt(max(0.0, 1.0 - self.a[i] ** 2)))
                        for i in range(3))

    def contiene(self, p):
        d = (p[0] - self.p1[0], p[1] - self.p1[1], p[2] - self.p1[2])
        t = _dot(d, self.a)
        if t < 0.0 or t > self.L:
            return False
        r = self.r1 + (self.r2 - self.r1) * t / self.L
        return _dot(d, d) - t * t <= r * r

    def mover(self, T):
        return Cil(_apply(T, self.p1), _apply(T, self.p2), self.r1, self.r2)


class _Combo(object):
    def __init__(self, *hijos):
        self.h = [x for x in hijos if x is not None]

    def mover(self, T):
        return self.__class__(*[x.mover(T) for x in self.h])


class Union(_Combo):
    tipo = 'union'

    def __init__(self, *hijos):
        _Combo.__init__(self, *hijos)
        self.bb = tuple((min(x.bb[i][0] for x in self.h), max(x.bb[i][1] for x in self.h)) for i in range(3))

    def contiene(self, p):
        for x in self.h:
            b = x.bb
            if (b[0][0] <= p[0] <= b[0][1] and b[1][0] <= p[1] <= b[1][1] and b[2][0] <= p[2] <= b[2][1]
                    and x.contiene(p)):
                return True
        return False


class Inter(_Combo):
    tipo = 'inter'

    def __init__(self, *hijos):
        _Combo.__init__(self, *hijos)
        self.bb = tuple((max(x.bb[i][0] for x in self.h), min(x.bb[i][1] for x in self.h)) for i in range(3))

    def contiene(self, p):
        for x in self.h:
            if not x.contiene(p):
                return False
        return True


class Resta(_Combo):
    """El primero menos todos los demas."""
    tipo = 'resta'

    def __init__(self, *hijos):
        _Combo.__init__(self, *hijos)
        self.bb = self.h[0].bb

    def contiene(self, p):
        if not self.h[0].contiene(p):
            return False
        for x in self.h[1:]:
            b = x.bb
            if (b[0][0] <= p[0] <= b[0][1] and b[1][0] <= p[1] <= b[1][1] and b[2][0] <= p[2] <= b[2][1]
                    and x.contiene(p)):
                return False
        return True


EU, EV, EW = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def caja(u0, u1, v0, v1, w0, w1):
    return Caja(((u0 + u1) / 2.0, (v0 + v1) / 2.0, (w0 + w1) / 2.0), EU, EV, abs(u1 - u0), abs(v1 - v0), abs(w1 - w0))


def cil_w(u, v, w0, w1, r, r2=None):
    return Cil((u, v, w0), (u, v, w1), r, r2)


def cil_v(u, w, v0, v1, r):
    return Cil((u, v0, w), (u, v1, w), r)


def cil_u(v, w, u0, u1, r):
    return Cil((u0, v, w), (u1, v, w), r)


def hexagono_w(u, v, w0, w1, entrecaras, giro_grados=0.0):
    """Prisma hexagonal con eje en w: tres cajas a 60 grados."""
    cajas = []
    for k in range(3):
        a = math.radians(giro_grados + 60.0 * k)
        cajas.append(Caja((u, v, (w0 + w1) / 2.0), (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0),
                          entrecaras, 4.0 * entrecaras, abs(w1 - w0)))
    return Inter(*cajas)


def ranura_arco(radio, ancho, centro_grados, semi_grados, w0, w1):
    """Ranura de arco con centro en el eje w (u = v = 0), de extremos redondos."""
    G = 4.0 * radio
    medio = (w0 + w1) / 2.0
    alto = abs(w1 - w0)
    anillo = Resta(cil_w(0.0, 0.0, w0, w1, radio + ancho / 2.0), cil_w(0.0, 0.0, w0 - 1.0, w1 + 1.0, radio - ancho / 2.0))
    lados = []
    for signo in (-1.0, 1.0):
        # semiespacio del lado de adentro de cada extremo de la ranura
        a = math.radians(centro_grados + signo * semi_grados)
        n = (signo * math.sin(a), -signo * math.cos(a), 0.0)     # apunta hacia el centro de la ranura
        lados.append(Caja((n[0] * G / 2.0, n[1] * G / 2.0, medio), n, (-n[1], n[0], 0.0), G, 2.0 * G, alto))
    puntas = []
    for signo in (-1.0, 1.0):
        a = math.radians(centro_grados + signo * semi_grados)
        puntas.append(cil_w(radio * math.cos(a), radio * math.sin(a), w0, w1, ancho / 2.0))
    return Union(Inter(anillo, lados[0], lados[1]), puntas[0], puntas[1])


def filete_w(uc, vc, su, sv, r, w0, w1):
    """Relleno redondeado en una esquina interior, con eje en w. (su, sv) apuntan al hueco."""
    u0, u1 = sorted((uc - su * 1.0, uc + su * r))
    v0, v1 = sorted((vc - sv * 1.0, vc + sv * r))
    return Resta(caja(u0, u1, v0, v1, w0, w1), cil_w(uc + su * r, vc + sv * r, w0 - 1.0, w1 + 1.0, r))


def filete_v(uc, wc, su, sw, r, v0, v1):
    """Igual que filete_w, con eje en v. (su, sw) apuntan al hueco."""
    u0, u1 = sorted((uc - su * 1.0, uc + su * r))
    w0, w1 = sorted((wc - sw * 1.0, wc + sw * r))
    return Resta(caja(u0, u1, v0, v1, w0, w1), cil_v(uc + su * r, wc + sw * r, v0 - 1.0, v1 + 1.0, r))


def polar(radio, grados):
    return (radio * math.cos(math.radians(grados)), radio * math.sin(math.radians(grados)))


def idx_pos(grados):
    """(u, w) de un barreno de indice. El angulo se mide desde la direccion bisagra -> pantalla."""
    a = math.radians(grados)
    return (IDX_R * math.sin(a), W_P - IDX_R * math.cos(a))


# --------------------------------------------------------------------------
# Piezas impresas (pose nominal: bisagra en 0 grados y nivel en 0 grados)
# --------------------------------------------------------------------------
def marco():
    s = [caja(-VIGA_U, VIGA_U, VIGA_V0, VIGA_V1, W_F, W_B),
         caja(-VIGA_U, VIGA_U, -VIGA_V1, -VIGA_V0, W_F, W_B),
         caja(-PILAR_U, PILAR_U, -(VIGA_V0 + 1.0), VIGA_V0 + 1.0, W_F, W_B),
         cil_w(0.0, 0.0, W_F, W_B, CUBO_R)]
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            s.append(cil_w(su * OREJA_U, sv * OREJA_V, W_OREJA, W_B, POSTE_R))
            s.append(filete_w(su * PILAR_U, sv * VIGA_V0, su, -sv, 8.0, W_F, W_B))
    if PROTECTOR:
        s.append(caja(PROT_U0, PROT_U1, PROT_V_INT - PROT_E, -VIGA_V1 + 1.0, W_B - 4.0, W_B))
        s.append(caja(PROT_U0, PROT_U1, PROT_V_INT - PROT_E, PROT_V_INT, PROT_W0, W_B))
    h = []
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            h.append(cil_w(su * OREJA_U, sv * OREJA_V, W_OREJA - 1.0, W_B + 1.0, M5_PASO / 2.0))
    for k in range(ESP_N):
        g = 360.0 * k / ESP_N
        u, v = polar(ESP_R, g)
        h.append(cil_w(u, v, W_F - 1.0, W_B + 1.0, M5_PASO / 2.0))
        h.append(hexagono_w(u, v, W_F - 1.0, W_F + ESP_CAJA_H, M5_HEX, g))
    rp = PILOTO_R + PILOTO_HOLGURA
    h.append(cil_w(0.0, 0.0, W_B - PILOTO_H - 1.0, W_B + 1.0, rp - 1.0, rp + PILOTO_H + 1.0))
    h.append(cil_w(0.0, 0.0, W_F - 1.0, W_B - PILOTO_H, rp))
    return Resta(Union(*s), *h)


def eslabon():
    v0, v1 = -ESL_E / 2.0, ESL_E / 2.0
    wc = W_B + CAB_E
    s = [caja(-CAB_U, CAB_U, v0, v1, W_B, wc),
         cil_w(0.0, 0.0, W_B + 1.0, W_B - PILOTO_H, PILOTO_R + PILOTO_H + 1.0, PILOTO_R),
         caja(-OJO_BASE_U, OJO_BASE_U, v0, 0.0, wc - 1.0, OJO_BASE_W1),
         cil_v(0.0, W_P, v0, 0.0, OJO_R)]
    for g in IDX_ESLABON:
        u, w = idx_pos(g)
        s.append(cil_v(u, w, v0, 0.0, BOSS_R))
        largo = math.hypot(u, w - W_P)
        eje = (u / largo, 0.0, (w - W_P) / largo)
        s.append(Caja((u / 2.0, v0 / 2.0, (w + W_P) / 2.0), eje, EV, largo, abs(v0), 2.0 * BOSS_R))
    for su in (-1.0, 1.0):
        s.append(filete_v(su * OJO_BASE_U, wc, su, 1.0, OJO_FILETE, v0, 0.0))
    h = [ranura_arco(ESP_R, M5_PASO, 0.0, RANURA_SEMI, W_B - 1.0, wc + 1.0),
         ranura_arco(ESP_R, M5_PASO, 180.0, RANURA_SEMI, W_B - 1.0, wc + 1.0),
         cil_v(0.0, W_P, v0 - 1.0, 1.0, M5_JUSTO / 2.0)]
    for g in IDX_ESLABON:
        u, w = idx_pos(g)
        h.append(cil_v(u, w, v0 - 1.0, 1.0, M5_JUSTO / 2.0))
    return Resta(Union(*s), *h)


def _taladro_y_tornillos(tubo):
    return [cil_u(V_T, W_T, -MORD_U - 5.0, MORD_U + 5.0, radio_taladro(tubo)),
            cil_v(0.0, W_T - ABR_TORN, V_T - MORD_E - 5.0, ESL_E / 2.0 + 5.0, M5_PASO / 2.0),
            cil_v(0.0, W_T + ABR_TORN, V_T - MORD_E - 5.0, ESL_E / 2.0 + 5.0, M5_PASO / 2.0)]


def mordaza(tubo=None):
    """Mitad de la abrazadera que lleva la oreja de la bisagra."""
    v1 = ESL_E / 2.0
    s = [caja(-MORD_U, MORD_U, V_T + ABR_HUELGO, v1, W_T - MORD_W, W_T + MORD_W),
         cil_v(0.0, W_P, 0.0, v1, OREJA_R),
         caja(-MORD_U, MORD_U, 0.0, v1, W_P, W_T - MORD_W + 1.0)]
    h = _taladro_y_tornillos(tubo)
    h.append(cil_v(0.0, W_P, -1.0, v1 + 1.0, M5_JUSTO / 2.0))
    for g in IDX_OREJA:
        u, w = idx_pos(g)
        h.append(cil_v(u, w, -1.0, v1 + 1.0, M5_JUSTO / 2.0))
    return Resta(Union(*s), *h)


def tapa(tubo=None):
    """La otra mitad de la abrazadera."""
    return Resta(caja(-MORD_U, MORD_U, V_T - ABR_HUELGO - MORD_E, V_T - ABR_HUELGO, W_T - MORD_W, W_T + MORD_W),
                 *_taladro_y_tornillos(tubo))


# --------------------------------------------------------------------------
# Referencias: pantalla, clavijas, tubo y tornilleria
# --------------------------------------------------------------------------
def pantalla():
    """Envolvente simplificada de la pantalla, por partes con nombre."""
    p = {'cuerpo': caja(-OREJA_U0, OREJA_U0, -CUERPO_V, CUERPO_V, 0.0, 10.6),
         'pcb': caja(-PCB_U, PCB_U, PCB_V0, PCB_V1, 10.6, W_PCB),
         'hdmi': caja(HDMI[0], HDMI[1], HDMI[2], HDMI[3], W_PCB, HDMI[4]),
         'corriente': caja(DC[0], DC[1], DC[2], DC[3], W_PCB, DC[4]),
         'clema': caja(CLEMA[0], CLEMA[1], CLEMA[2], CLEMA[3], W_PCB, CLEMA[4]),
         'conector_flex': caja(FPC[0], FPC[1], FPC[2], FPC[3], W_PCB, FPC[4]),
         'flex': Union(caja(FLEX_ANCHO[0], FLEX_ANCHO[1], FLEX_ANCHO[2], FLEX_ANCHO[3], W_FLEX[0], W_FLEX[1]),
                       caja(FLEX_COLA[0], FLEX_COLA[1], FLEX_COLA[2], FLEX_COLA[3], W_PCB, W_FLEX[1]))}
    orejas = []
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            u0, u1 = sorted((su * OREJA_U0, su * OREJA_U1))
            v0, v1 = sorted((sv * OREJA_V0, sv * OREJA_V1))
            orejas.append(Resta(caja(u0, u1, v0, v1, W_OREJA - OREJA_E, W_OREJA),
                                cil_w(su * OREJA_U, sv * OREJA_V, W_OREJA - OREJA_E - 1.0, W_OREJA + 1.0, OREJA_D / 2.0)))
    p['orejas'] = Union(*orejas)
    p['tornillos_pcb'] = Union(*[cil_w(u, v, W_PCB, W_TORNILLO_PCB, 3.4) for u, v in TORNILLOS_PCB])
    return p


def clavijas():
    """Espacio que ocupan las clavijas rectas de HDMI y de corriente."""
    hu = (HDMI[0] + HDMI[1]) / 2.0
    hv = (HDMI[2] + HDMI[3]) / 2.0
    return {'clavija_hdmi': caja(hu - CLAVIJA_HDMI[1] / 2.0, hu + CLAVIJA_HDMI[1] / 2.0,
                                 hv - CLAVIJA_HDMI[0] / 2.0, hv + CLAVIJA_HDMI[0] / 2.0, HDMI[4], CLAVIJA_HDMI[2]),
            'clavija_corriente': cil_w(DC_EJE[0], DC_EJE[1], DC[4], CLAVIJA_DC[1], CLAVIJA_DC[0])}


def tubo(largo=260.0, diam=None):
    d = TUBO if diam is None else diam
    return cil_u(V_T, W_T, -largo / 2.0, largo / 2.0, d / 2.0)


def _tornillo(asiento, direccion, largo, cabeza_r, cabeza_h):
    """Cabeza del lado contrario a `direccion`, apoyada en `asiento`; la cana avanza `largo`."""
    d = _unit(direccion)
    atras = (asiento[0] - d[0] * cabeza_h, asiento[1] - d[1] * cabeza_h, asiento[2] - d[2] * cabeza_h)
    punta = (asiento[0] + d[0] * largo, asiento[1] + d[1] * largo, asiento[2] + d[2] * largo)
    return Union(Cil(atras, asiento, cabeza_r), Cil(asiento, punta, 2.5))


def _tuerca(base, direccion, con_rondana=True):
    """Rondana y tuerca de seguridad apoyadas en `base`, creciendo hacia `direccion`."""
    d = _unit(direccion)
    h0 = M5_RONDANA_H if con_rondana else 0.0
    a = (base[0] + d[0] * h0, base[1] + d[1] * h0, base[2] + d[2] * h0)
    b = (a[0] + d[0] * M5_TUERCA_H, a[1] + d[1] * M5_TUERCA_H, a[2] + d[2] * M5_TUERCA_H)
    piezas = [Cil(a, b, M5_HEX / math.sqrt(3.0))]
    if con_rondana:
        piezas.append(Cil(base, a, M5_RONDANA_R))
    return Union(*piezas)


# Lista de tornilleria: (clave, descripcion, cantidad)
LISTA = [
    ('M5x35_boton', 'Tornillo ISO 7380 M5 x 35, cabeza de boton (4 de las orejas y 2 de la bisagra)', 6),
    ('M5x50_boton', 'Tornillo ISO 7380 M5 x 50, cabeza de boton (abrazadera)', 2),
    ('M5x25_hex', 'Tornillo DIN 933 M5 x 25, cabeza hexagonal (esparragos de la junta de nivel)', 2),
    ('M5_seguridad', 'Tuerca de seguridad DIN 985 M5', 10),
    ('M5_rondana', 'Rondana plana DIN 125 M5', 14),
    ('hule', 'Tira de hule de 1 mm (EPDM, neopreno o camara de bici), 36 x 85 mm', 1),
]


def tornilleria(idx_grados=0.0, esp_grados=0.0):
    """Tornilleria en la pose nominal, por grupos. Las tuercas son cilindros del diametro entre vertices."""
    t = {}
    orejas = []
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            u, v = su * OREJA_U, sv * OREJA_V
            orejas.append(_tornillo((u, v, W_OREJA - OREJA_E), EW, 35.0, M5_CABEZA_R, M5_CABEZA_H))
            orejas.append(_tuerca((u, v, W_B), EW))
    t['orejas'] = Union(*orejas)
    esp = []
    for g in (esp_grados, esp_grados + 180.0):
        u, v = polar(ESP_R, g)
        esp.append(hexagono_w(u, v, W_F + ESP_CAJA_H - M5_HEX_H, W_F + ESP_CAJA_H, M5_HEX - 0.2, g))
        esp.append(cil_w(u, v, W_F + ESP_CAJA_H, W_F + ESP_CAJA_H + 25.0, 2.5))
        esp.append(_tuerca((u, v, W_B + CAB_E), EW))
    t['esparragos'] = Union(*esp)
    v1 = ESL_E / 2.0
    bis = []
    ui, wi = idx_pos(idx_grados)
    for u, w in ((0.0, W_P), (ui, wi)):
        bis.append(Cil((u, v1, w), (u, v1 + M5_RONDANA_H, w), M5_RONDANA_R))
        bis.append(_tornillo((u, v1 + M5_RONDANA_H, w), (0.0, -1.0, 0.0), 35.0, M5_CABEZA_R, M5_CABEZA_H))
        bis.append(_tuerca((u, -v1, w), (0.0, -1.0, 0.0)))
    t['bisagra'] = Union(*bis)
    abr = []
    v_bajo = V_T - ABR_HUELGO - MORD_E
    for w in (W_T - ABR_TORN, W_T + ABR_TORN):
        abr.append(Cil((0.0, v1, w), (0.0, v1 + M5_RONDANA_H, w), M5_RONDANA_R))
        abr.append(_tornillo((0.0, v1 + M5_RONDANA_H, w), (0.0, -1.0, 0.0), 50.0, M5_CABEZA_R, M5_CABEZA_H))
        abr.append(_tuerca((0.0, v_bajo, w), (0.0, -1.0, 0.0)))
    t['abrazadera'] = Union(*abr)
    return t


# --------------------------------------------------------------------------
# Poses
# --------------------------------------------------------------------------
def pose_nivel(grados):
    """Giro del eslabon (y de todo lo que va detras) respecto del marco."""
    return giro(EW, (0.0, 0.0, 0.0), grados)


def pose_bisagra(grados):
    """Pose de la abrazadera con la bisagra en `grados`: el barreno b del eslabon queda sobre el
    barreno a = grados + b de la oreja. Los angulos de indice crecen de -w hacia +u, al reves del
    giro de mano derecha sobre +v, y por eso aqui el giro va con el mismo signo."""
    return giro(EV, (0.0, 0.0, W_P), grados)


def indice_para(grados):
    """Par de barrenos (eslabon, oreja) que coinciden con la bisagra en `grados`, o None.

    `grados` es el angulo de la bisagra, el mismo que recibe pose_bisagra.
    """
    for b in IDX_ESLABON:
        for a in IDX_OREJA:
            if abs((grados + b) - a) < 1e-6:
                return (b, a)
    return None


# --------------------------------------------------------------------------
# Muestreo
# --------------------------------------------------------------------------
def _celdas(a, b, paso):
    """Centros de las celdas entre a y b, y el tamano real de cada celda. Al muestrear en el
    centro, dos piezas que solo comparten una cara no cuentan como choque."""
    n = max(1, int(math.ceil((b - a) / paso - 1e-9)))
    d = (b - a) / n
    return [a + (i + 0.5) * d for i in range(n)], d


def volumen(s, paso=1.0):
    """Volumen aproximado, en mm3, contando puntos de una rejilla."""
    us, du = _celdas(s.bb[0][0], s.bb[0][1], paso)
    vs, dv = _celdas(s.bb[1][0], s.bb[1][1], paso)
    ws, dw = _celdas(s.bb[2][0], s.bb[2][1], paso)
    n = 0
    for u in us:
        for v in vs:
            for w in ws:
                if s.contiene((u, v, w)):
                    n += 1
    return n * du * dv * dw


def cruce(a, b, paso=1.0, holgura=0.0):
    """Volumen aproximado, en mm3, que comparten a y b. Con `holgura`, b se prueba corrido esa
    distancia en las seis direcciones, para detectar que quedan mas cerca que eso."""
    lo = [max(a.bb[i][0], b.bb[i][0] - holgura) for i in range(3)]
    hi = [min(a.bb[i][1], b.bb[i][1] + holgura) for i in range(3)]
    if lo[0] >= hi[0] or lo[1] >= hi[1] or lo[2] >= hi[2]:
        return 0.0
    corr = [(0.0, 0.0, 0.0)]
    if holgura > 0.0:
        corr += [(holgura, 0, 0), (-holgura, 0, 0), (0, holgura, 0), (0, -holgura, 0), (0, 0, holgura), (0, 0, -holgura)]
    us, du = _celdas(lo[0], hi[0], paso)
    vs, dv = _celdas(lo[1], hi[1], paso)
    ws, dw = _celdas(lo[2], hi[2], paso)
    n = 0
    for u in us:
        for v in vs:
            for w in ws:
                if not a.contiene((u, v, w)):
                    continue
                for c in corr:
                    if b.contiene((u + c[0], v + c[1], w + c[2])):
                        n += 1
                        break
    return n * du * dv * dw


def caja_de(s):
    return tuple(round(s.bb[i][1] - s.bb[i][0], 2) for i in range(3))
