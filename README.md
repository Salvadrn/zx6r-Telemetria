# ZX-6R · Telemetría OBD2

Tablero de telemetría para la Kawasaki ZX-6R 636 (2013+), montado en una Raspberry Pi 5 dentro de una caja IP67 en la moto.
Lee los sensores de la moto (RPM, acelerador, temperatura, sonda O2, presión de admisión, batería) por un adaptador **ELM327 WiFi** y el ángulo del manubrio con un encoder magnético **AS5600**.
Lo muestra en una pantalla HDMI de 7″ que se maneja con dos botones en el manubrio, guarda cada lectura en una base SQLite local y la sirve a un visor web para verla en el celular, en vivo o después.
Este repo tiene el software (dos versiones, Python y C++), la lista de compras con precios y ligas, y las hojas de cableado.

Hay dos versiones con el mismo diseño, la misma base de datos y el mismo visor web:

| | [`python/`](python/) | [`cpp/`](cpp/) |
|---|---|---|
| Pantalla | Tkinter (canvas) | raylib (OpenGL) |
| Dependencias | solo biblioteca estándar + Tk | CMake, SQLite y raylib (CMake la descarga) |
| CPU en simulador¹ | 18.6 % de un núcleo, a 12 cuadros/s | 8.7 % de un núcleo, a 30 cuadros/s |
| Memoria¹ | 144 MB | 108 MB |

<sub>¹ Medido en una Mac con Apple Silicon, ventana de 1280×720, vista RESUMEN, con el simulador. En la Raspberry Pi 5 (2026-10-09, ventana de 1280×720 con el simulador), las dos versiones usan ~4 % de CPU: Python 40 MB y C++ 84 MB. En C++ se compila en 92 s con 2 núcleos.</sub>

> **Estado:** las dos versiones están probadas con el simulador y con un ELM327 falso en la red local (lectura, reconexión, base de datos, visor web y calibración de la dirección). **No se han probado en la moto.** Según el manual de servicio, la ECU se diagnostica con el sistema propio de Kawasaki (KDS) y es probable que no conteste los PIDs OBD2 estándar que usa la app. Antes de comprar nada, haz la prueba de 5 minutos de la [hoja de conexión](docs/conexion.html).

<p align="center"><img src="docs/tablero-resumen.png" width="760" alt="Vista RESUMEN del tablero"></p>
<p align="center">
  <img src="docs/tablero-o2.png" width="250" alt="Vista O2">
  <img src="docs/tablero-direccion.png" width="250" alt="Vista DIRECCIÓN">
  <img src="docs/tablero-temp-bateria.png" width="250" alt="Vista TEMP · BATERÍA">
</p>
<p align="center">
  <img src="docs/web-en-vivo.jpg" width="230" alt="Visor web en vivo en el celular">
  <img src="docs/web-sesion.jpg" width="230" alt="Sesión guardada en el visor web">
</p>
<p align="center">
  <img src="docs/tablero-alerta.png" width="380" alt="Líneas de la gráfica en rojo y verde al pasar los límites">
  <img src="docs/tablero-destello.png" width="380" alt="Destello rojo al cambiar de vista">
</p>
<p align="center"><sub>Tablero de la versión C++ a 1024 × 600, el tamaño de la pantalla de 7″, y visor web en el celular. Todo con datos del simulador. Abajo, a la izquierda: al pasar un límite solo cambia de color la línea de la gráfica, roja arriba del límite alto y verde abajo del bajo (en esta foto los límites están bajados para que se vea). A la derecha: el destello rojo al cambiar de vista, que dura 0.3 s (aquí alargado para poder capturarlo).</sub></p>

## Qué hace

- **Siempre leyendo.** Empieza a leer en cuanto se abre. Si se pierde el ELM327, reintenta cada 2 s indefinidamente. Un valor que lleva más de 3 s sin actualizarse se pone gris, para que nunca confundas un dato viejo con uno vivo.
- **Un botón cambia de vista.** ▶ siguiente, ◀ anterior. Vistas:
  - **RESUMEN**: todos los valores;
  - **O2**: la sonda a alta frecuencia, con los cruces rico/pobre;
  - **MOTOR**: RPM, TPS y MAP;
  - **DIRECCIÓN**;
  - **TEMP · BATERÍA**.
- **La O2 se lee en cada vuelta.** Los demás sensores se leen según su periodo: la temperatura cada 2 s y la batería cada 5 s. Con OBD2 estándar y un ELM327 que responde en ~30 ms (medido con uno falso), la O2 llega a ~8 lecturas/s. Si la moto solo habla KDS, el total baja a ~7 lecturas/s repartidas entre todos los sensores (dato de la investigación, no medido).
- **Dirección a 25 lecturas/s.** Va en su propio hilo; no depende del ELM327.
- **Guarda todo en SQLite.** Cada vez que se abre crea una sesión y guarda en lotes cada segundo.
- **Visor web.** Abre `http://<ip-de-la-pi>:8080` desde el celular o la laptop. Tiene valores en vivo, lista de sesiones, gráficas, descarga en CSV y los botones para calibrar la dirección. No usa internet.
- **Simulador.** Con `OBD2_SIM=1` todo funciona sin moto. Las sesiones simuladas quedan marcadas como `SIM`.

```mermaid
flowchart LR
  ELM["ELM327 WiFi<br/>192.168.0.10:35000"] <-- TCP --> R["Hilo lector<br/>(siempre leyendo)"]
  AS["AS5600<br/>(dirección)"] -- I²C --> ST["Hilo de dirección<br/>25 Hz"]
  R --> M["Memoria<br/>últimas 1500 lecturas"]
  ST --> M
  M --> UI["Pantalla<br/>Tk o raylib"]
  BTN["Botones del manubrio"] -- teclas --> UI
  M --> W["Hilo escritor<br/>lote cada 1 s"] --> DB[("SQLite<br/>~/obd2_logs/telemetria.db")]
  DB --> WEB["Visor web :8080"]
  M --> WEB
  WEB -- WiFi --> PH["Celular / laptop"]
```

## Pretest (antes de comprar casi todo)

Con el cable adaptador y tu ELM327 se sabe en unos minutos si la moto habla OBD2 estándar o KDS, y si tu ELM327 lo entiende. Conecta la computadora al WiFi del ELM327, pon la llave en ON con el motor apagado y corre:

```bash
python3 tools/pretest.py
```

No necesita instalar nada. Solo **lee** datos: no borra códigos ni escribe en la ECU. Al final te dice una de estas cuatro cosas:

- habla OBD2 estándar y la app funciona tal cual, con la lista de qué sensores contestan;
- habla KDS y tu ELM327 lo entiende, así que no compres otra interfaz (la app necesita su modo KDS);
- tu ELM327 es un clon que no acepta el inicio KDS: compra el OBDLink EX;
- la ECU no contestó, con qué revisar.

El registro completo queda en `~/obd2_logs/pretest_<fecha>.txt`.

Para ver cómo se ve cada resultado sin la moto: `python3 tools/pretest.py --demo kds`. Las otras opciones de `--demo` son `obd2`, `clon` y `sin-ecu`.

## Qué comprar

La lista completa está en **[`BOM.xlsx`](BOM.xlsx)** (Excel) y en [`BOM.csv`](BOM.csv), con el precio de cada pieza en pesos y su liga. Todo es de Amazon México y MercadoLibre, menos la pantalla, que se pide a Newhaven. Los precios de MercadoLibre se revisaron el 2026-12-14, los de Amazon el 2026-10-13 (después no se pudo abrir Amazon) y el de la pantalla el 2026-12-17; cambian seguido. El Excel calcula los totales solo y tiene una columna de estado (Pendiente / Pedido / Llegó) para ir marcando lo que compras. Va en fases:

| Fase | Qué | Aprox. |
|---|---|---|
| 1 · Prueba | Solo el cable adaptador KDS → OBD2, para ver si tu Steren habla con la moto | ~$463 |
| 2 · Montaje | microSD, ventilador y pila del reloj de la Pi 5, energía (convertidor DROK, TVS, toma de fusible, fusibles, cable), pantalla Newhaven (~$1,960) con su clavija de corriente y su adaptador HDMI en ángulo, cables HDMI y pasamuros, caja y prensaestopas, tornillería del soporte, botones con conector pogo magnético, sensor de dirección y cableado | ~$7,748 + envíos + 3 renglones sin precio |
| 3 · Condicional | OBDLink EX, solo si el Steren no pasa la prueba | ~$1,668 |

Fases 1 + 2: **$8,210.31** ($5,235.82 en Amazon, $1,014.23 en MercadoLibre y $1,960.26 en Newhaven). Con la fase 3: **$9,878.67**. Faltan de sumar tres renglones sin precio: la clavija de corriente de la pantalla, el adaptador HDMI en ángulo y la tornillería del soporte.

El conector pogo magnético (2 piezas de $139.44, cada una es un par macho-hembra; una queda de repuesto) va entre los botones y la caja para que el manubrio se quite sin desatornillar cables. Ver [Botones del manubrio](#botones-del-manubrio).

La computadora no se compra: es la Raspberry Pi 5 de 8 GB del proyecto ISIC (ver abajo).

La pantalla de la moto es la **Newhaven NHD-7.0-HDMI-HR-RSXP**: 7″, 1024 × 600, 1100 cd/m² y sin touch, que la aplicación no usa. El [soporte impreso](cad/soporte_pantalla/README.md) está hecho para ella. La HDMI de 7″ con touch que ya tienes sirve para probar en la mesa.

Los envíos no están incluidos. La pantalla viene de Estados Unidos: pide el total con envío e impuestos antes de pagarla.

## Documentos

Ábrelos en el navegador desde la carpeta del repo (GitHub no muestra el HTML).

- [`docs/conexion.html`](docs/conexion.html): la hoja principal. Prueba de protocolo, esquemático completo, pin por pin y la lista de compras con marca y modelo.
- [`docs/cableado/0-sistema.html`](docs/cableado/0-sistema.html): vista general, cómo se conecta todo el sistema en la moto.
- [`docs/cableado/1-alimentacion.html`](docs/cableado/1-alimentacion.html): energía, de la batería a la toma de fusible, el TVS, el convertidor DROK, el USB-C de la Pi y la clavija de la pantalla.
- [`docs/cableado/2-diagnostico.html`](docs/cableado/2-diagnostico.html): el ELM327 (o el OBDLink EX) en el conector KDS de 4 pines con el cable adaptador.
- [`docs/cableado/3-pantalla.html`](docs/cableado/3-pantalla.html): video y corriente de la pantalla Newhaven de 7″, con el pasamuros HDMI de la caja.
- [`docs/cableado/4-botones.html`](docs/cableado/4-botones.html): los dos botones del manubrio a GPIO17 y GPIO27, pasando por el conector pogo.
- [`docs/cableado/5-direccion.html`](docs/cableado/5-direccion.html): el sensor AS5600 por I²C y su montaje con el imán en el eje de la dirección.
- [`cad/soporte_pantalla/README.md`](cad/soporte_pantalla/README.md): el soporte impreso de la pantalla, con los STL, la tornillería y la barra de prueba que se imprime primero.

## Conexión en la moto

La hoja completa, pin por pin, está en **[`docs/conexion.html`](docs/conexion.html)**. Ábrela en el navegador desde la carpeta del repo, porque GitHub no muestra el HTML. Incluye el esquemático, la prueba del protocolo y la lista de compras con marca y modelo. Lo esencial, sacado del manual de servicio (ZX636ED/FD):

- **El conector de diagnóstico no es el OBD2 de 16 pines.** Es el conector KDS de 4 cables bajo el asiento trasero, junto al sensor de caída. Necesitas un cable adaptador "Kawasaki 4 pines → OBD2 16 pines".
- **Ese conector da 12 V solo con la llave puesta.** El cable BR/W sale del relevador principal de la ECU (manual 3-42), así que el ELM327 se apaga con la moto y no descarga la batería. No alimentes la Pi de ahí.
- **El protocolo probablemente es KDS:** KWP2000 por línea K, con la ECU en la dirección 0x11 y el servicio `21 xx`, no el modo `01` de OBD2. Si la prueba de la hoja confirma que no contesta el modo 01, hay que agregar el modo KDS a la app.
- **El WiFi del ELM327 acepta una sola app a la vez.** Esa conexión la usa la Pi.
- **La computadora es la Raspberry Pi 5 del proyecto ISIC**, nunca los dos a la vez. Cada proyecto tiene su microSD y se cambia con la Pi apagada; el cableado se queda en la moto y la Pi entra y sale de su caja. El convertidor no negocia USB-PD: la Pi 5 supone una fuente de 3 A y deja 600 mA para sus USB. Si algo se alimenta de esos USB, el `config.txt` de la microSD de la moto lleva `usb_max_current_enable=1` (sube el límite a 1.6 A). No uses `PSU_MAX_CURRENT` en la EEPROM: esa configuración viaja con la placa cuando regresa al ISIC.

## Sensores

| Sensor | Fuente | Rango en pantalla | Se lee | Notas |
|---|---|---|---|---|
| RPM | PID `010C` | 0–16000 rpm | cada 0.25 s | ámbar ≥ 14000, rojo ≥ 15500 rpm (por confirmar contra la zona roja de tu tacómetro; el manual no la publica) |
| TPS (acelerador) | PID `0111` | 0–100 % | cada 0.25 s | |
| Temperatura refrigerante | PID `0105` | 40–120 °C | cada 2 s | ámbar ≥ 105 °C, rojo ≥ 115 °C; línea en 100 °C, donde se prende el ventilador (manual, cap. 4) |
| O2 B1S1 | PID `0114` | 0–1 V | en cada vuelta | solo en las versiones que la traen; línea en 0.45 V (λ = 1); verde ≤ 0.10 V, rojo ≥ 0.90 V (el número cambia solo si se sostiene 1 s) |
| MAP (presión de admisión) | PID `010B` | 20–120 kPa | cada 0.25 s | línea en 101 kPa (presión atmosférica) |
| Batería | `ATRV` del ELM327 | 11–15 V | cada 5 s | ámbar ≤ 12.2 V, verde ≤ 11.5 V, rojo ≥ 15.5 V (sobrecarga) |
| Dirección | AS5600 por I²C | −40…40 ° | 25 por segundo | negativo = izquierda |
| "MAP derecho" | `2201F0` | 20–120 kPa | cada 0.5 s | **apagado** (`OBD2_MAP_R=1`). Según el manual, el segundo sensor de presión de esta moto mide la presión **atmosférica**, no un lado derecho |

Los umbrales están en la tabla `SENSORS` de cada versión y son configurables. Al pasar un límite crítico solo cambia de color la línea de la gráfica: roja en el tramo que pasa el límite alto y verde en el que baja del límite bajo, cortada justo en la línea del límite. Las tarjetas no se rellenan. El número grande se pone ámbar cerca del límite, rojo al pasar el alto y verde al pasar el bajo. Cada vez que cambias de vista, el marco de la pantalla y la pestaña nueva dan un destello rojo brillante de 0.3 s.

Si la ECU no responde un PID, ese valor muestra `N/D` y los demás siguen funcionando. Si no responde ninguno, el indicador de arriba dice **SIN DATOS ECU**.

## Sensor de dirección (AS5600)

Usa un encoder magnético: un imán en el eje de la dirección y el sensor fijo al cuadro, a 0.5–3 mm, sin tocarse. No se usó un servo como encoder: sus engranes acoplados a la dirección se pueden trabar, y su juego (~1°) es grande para los pocos grados que se gira a velocidad.

| AS5600 | Raspberry Pi 5 |
|---|---|
| VCC | pin 1 (3.3 V) |
| GND | pin 9 |
| SDA | pin 3 (GPIO2) |
| SCL | pin 5 (GPIO3) |
| DIR | a GND (fija el sentido; no lo dejes al aire) |

- Activa el I²C con `sudo raspi-config` (Interface Options → I2C).
- El cable debe medir menos de 50 cm, así que la Pi va al frente, cerca del tablero.
- **Calibrar:** con la moto derecha, en el visor web toca **Fijar centro**. Si los lados salen al revés, toca **Invertir**. En un teclado conectado a la Pi, la tecla `C` también fija el centro. La calibración se guarda en `~/obd2_logs/direccion.json` y las dos versiones la comparten.
- **Sin el sensor conectado**, la vista DIRECCIÓN dice "SIN SENSOR" y todo lo demás sigue funcionando.

## Install

En la Raspberry Pi 5 con Raspberry Pi OS Trixie (con escritorio). Así quedó instalada y probada con el simulador el 2026-10-09. En la moto todavía no se ha probado.

**1. Bajar el repo.** Es público, así que no hace falta iniciar sesión en GitHub:

```bash
git clone https://github.com/Salvadrn/zx6r-Telemetria.git ~/zx6r-analizador
```

**2. Python.** Raspberry Pi OS con escritorio ya trae Python 3 y Tk. Si falta Tk:

```bash
sudo apt install python3-tk
```

**3. C++.** Instala los paquetes (piden la contraseña de la Pi) y compila con 2 núcleos:

```bash
sudo apt install -y build-essential cmake libsqlite3-dev libx11-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev libgl1-mesa-dev
cd ~/zx6r-analizador
cmake -S cpp -B cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build cpp/build -j2
```

La primera vez tarda ~1.5 min porque descarga y compila raylib. Compila con 2 núcleos y no con 4: con 4 y una fuente débil esta Pi ya se apagó por bajo voltaje.

**4. Probar con el simulador** en la pantalla de la Pi:

```bash
cd ~/zx6r-analizador/python && OBD2_SIM=1 OBD2_WINDOWED=1 python3 analizador.py
cd ~/zx6r-analizador && OBD2_SIM=1 OBD2_WINDOWED=1 ./cpp/build/zx6r
```

Sin `OBD2_SIM=1` se conectan al ELM327 y abren en pantalla completa. Si lo lanzas por SSH desde otra computadora, primero corre `export DISPLAY=:0 WAYLAND_DISPLAY=wayland-0 XDG_RUNTIME_DIR=/run/user/$(id -u)` para que abra en el monitor de la Pi.

**5. Actualizar** después de un cambio en GitHub:

```bash
cd ~/zx6r-analizador && git pull && cmake --build cpp/build -j2
```

**Medido en la Pi 5** (simulador, ventana de 1280×720):

| | Python | C++ |
|---|---|---|
| CPU | ~4 % | ~4 % |
| Memoria | 40 MB | 84 MB |
| Lecturas por segundo | 85 | 85 |

En las dos el visor web contesta. Compilar C++ tardó 92 s; durante la compilación la Pi marcó 4.88 V como mínimo y 49 °C como máximo, sin avisos de bajo voltaje.

**Lo que falta, en la microSD de la moto.** No se hizo en la del ISIC para no tocar ese proyecto:

- Activar I²C y los botones en `/boot/firmware/config.txt` (ver [Botones del manubrio](#botones-del-manubrio) y [Sensor de dirección](#sensor-de-dirección-as5600)).
- En el mismo archivo, `usb_max_current_enable=1` si algo se alimenta de los USB de la Pi.
- Conectar la Pi al WiFi del ELM327 con IP fija (sección 5 de la [hoja de conexión](docs/conexion.html)).
- Que el tablero abra solo al prender la Pi (abajo).

**Que el tablero abra solo.** En la microSD de la moto, con la versión C++ ya compilada:

```bash
~/zx6r-analizador/tools/arranque/instalar.sh
sudo reboot
```

- Espera a que el escritorio tenga pantalla y abre la versión C++; si no está compilada, la de Python.
- Si la app se cae, vuelve a abrir en 2 segundos. Si la cierras con `Esc`, se queda cerrada hasta el siguiente encendido.
- La configuración (por ejemplo `OBD2_DB`, para guardar en una memoria USB) va en `~/.config/zx6r.env`, una variable por línea. Si la USB no aparece en 20 segundos, guarda en `~/obd2_logs` (con la raíz de solo lectura, eso se borra al apagar).
- El instalador avisa si la Pi no entra sola al escritorio o si la pantalla se apaga a los 10 minutos.
- Si vas a poner la raíz de solo lectura, instala esto antes: después, los cambios se borran en cada encendido.

```bash
systemctl --user stop zx6r        # cerrarlo, por ejemplo antes de abrirlo a mano
systemctl --user start zx6r       # abrirlo
journalctl --user -u zx6r -e      # ver qué pasó si no abre
~/zx6r-analizador/tools/arranque/instalar.sh quitar
```

Se probó en una máquina de GitHub con procesador ARM y una pantalla virtual: espera la pantalla, abre, y vuelve a abrir si se cae. **Falta probarlo en la Pi**, con su escritorio y la pantalla de verdad.

## Cómo correrlo

### Python

Necesita Python 3.9+ con Tk:

```bash
# macOS
brew install python-tk@3.14
# Raspberry Pi OS
sudo apt install python3-tk
```

```bash
cd python
OBD2_SIM=1 OBD2_WINDOWED=1 python3 analizador.py   # simulador en una ventana
python3 analizador.py                              # moto real, pantalla completa
OBD2_HEADLESS=1 python3 analizador.py              # sin pantalla: solo lee, guarda y sirve la web
```

### C++

```bash
# macOS
brew install cmake
# Raspberry Pi OS
sudo apt install build-essential cmake libsqlite3-dev libx11-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev libgl1-mesa-dev
```

```bash
cmake -S cpp -B cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build cpp/build -j2   # en la Pi, 2 núcleos: con 4 y una fuente débil la Pi 5 se apaga por bajo voltaje
OBD2_SIM=1 OBD2_WINDOWED=1 ./cpp/build/zx6r   # simulador en una ventana
./cpp/build/zx6r                               # moto real, pantalla completa
```

La primera vez CMake descarga raylib 5.5 (42 MB) y la compila; en la Mac tardó ~2 minutos. Después, compilar tarda unos segundos.

### Teclas

| Acción | Teclas |
|---|---|
| Siguiente vista | → · Espacio · Enter · Av Pág · ↓ · N |
| Vista anterior | ← · Retroceso · Re Pág · ↑ · P |
| Fijar el centro de la dirección | C |
| Salir | Esc |

## Botones del manubrio

Las dos versiones escuchan **teclas**, así que sirve cualquier botón que mande una tecla:

1. **Control Bluetooth o USB para manubrio.** Casi todos mandan flechas, Enter o teclas de volumen. Si el tuyo manda otra tecla, agrégala a `NEXT_KEYS` / `PREV_KEYS`.
2. **Botones a GPIO en la Raspberry Pi con el overlay `gpio-key`.** El kernel los convierte en teclas; no hace falta código. Conecta cada botón entre el GPIO y GND. Agrega esto a `/boot/firmware/config.txt` (`/boot/config.txt` antes de Bookworm), con los comentarios en su propia línea, y reinicia:
   ```ini
   # botón ▶ siguiente (GPIO17, pin 11)
   dtoverlay=gpio-key,gpio=17,active_low=1,gpio_pull=up,keycode=106
   # botón ◀ anterior (GPIO27, pin 13)
   dtoverlay=gpio-key,gpio=27,active_low=1,gpio_pull=up,keycode=105
   ```
3. **Solo Python: `gpiozero`.** `pip install gpiozero` y `BTN_NEXT_GPIO=17 BTN_PREV_GPIO=27 python3 analizador.py`.

**Conector pogo para quitar el manubrio.** Entre los botones y la caja va un conector pogo magnético contra agua de 6 pines, usando 2 pines por línea (▶ siguiente, ◀ anterior y GND), para separar el manubrio sin desatornillar nada. El camino completo es: botón Langir (contacto NA, terminales de tornillo) → cable de 3 hilos → pogo junto al manubrio → cable → prensaestopas PG7 → conector Dupont 1×7 en la Pi (pin 9 GND, pin 11 GPIO17 ▶, pin 13 GPIO27 ◀). El AS5600 no pasa por el pogo: va fijo al cuadro. Con la vibración, los contactos pogo pueden rebotar y mandar dos toques; por eso las dos versiones ignoran un segundo cambio de vista que llegue antes de `OBD2_BTN_MS` milisegundos (250 por defecto; `0` lo apaga).

Los botones y el filtro `OBD2_BTN_MS` se probaron con teclas y con un `gpiozero` simulado. Falta probarlos en una Pi con botones físicos y con el pogo real, y nada de esto se ha probado en la moto.

## Ver los datos después

**En el celular.** Conéctalo a la misma red que la Pi y abre la dirección que aparece abajo a la derecha del tablero (`WEB 192.168.0.11:8080`). La pestaña **SESIONES** muestra cada sesión con sus gráficas y el botón **Descargar CSV**. Que el celular se conecte por el WiFi del ELM327 no está probado; la hoja de conexión explica cómo comprobarlo.

**En la base de datos.** El archivo es `~/obd2_logs/telemetria.db`, el mismo para las dos versiones:

```sql
-- sessions(id, started, sim)         una fila por cada vez que se abrió la app
-- samples(session, t, sensor, value) una fila por lectura; t = segundos desde el inicio
SELECT sensor, MIN(value), MAX(value), AVG(value) FROM samples WHERE session = 3 GROUP BY sensor;
```

```bash
sqlite3 -header -csv ~/obd2_logs/telemetria.db "SELECT t, value FROM samples WHERE session = 3 AND sensor = 'steer'" > direccion.csv
```

**API**, por si quieres conectarla a otra cosa:
- `GET /api/live?trace=30`
- `GET /api/sessions`
- `GET /api/session/<id>` y `/api/session/<id>.csv`
- `POST /api/steer/center` y `POST /api/steer/invert`

## Configuración

Todo se configura con variables de entorno, con los mismos nombres en las dos versiones.

| Variable | Default | Qué hace |
|---|---|---|
| `OBD2_SIM` | `0` | `1` = datos simulados |
| `OBD2_IP` / `OBD2_PORT` | `192.168.0.10` / `35000` | dirección del ELM327 |
| `OBD2_WINDOWED` | `0` | `1` = ventana en vez de pantalla completa |
| `OBD2_SIZE` | `1280x720` | tamaño de esa ventana, `ANCHOxALTO`; `1024x600` = la pantalla de 7" de la moto. En pantalla completa no cuenta: toma el tamaño de la pantalla |
| `OBD2_FLASH_MS` | `300` | duración en milisegundos del destello rojo al cambiar de vista; `0` lo apaga |
| `OBD2_BTN_MS` | `250` | ignora otro cambio de vista que llegue antes de estos milisegundos (rebote de los contactos pogo del manubrio con la vibración); `0` lo apaga |
| `OBD2_HEADLESS` | `0` | `1` = sin pantalla: solo lee, guarda y sirve la web |
| `OBD2_FPS` | `12` Python · `30` C++ | cuadros por segundo de la pantalla |
| `OBD2_DB` | `~/obd2_logs/telemetria.db` | archivo SQLite |
| `OBD2_WEB_PORT` | `8080` | puerto del visor web (`0` lo apaga) |
| `OBD2_STEER` | `1` | `0` = sin sensor de dirección |
| `OBD2_I2C_BUS` | `1` | bus I²C del AS5600 (`/dev/i2c-1`) |
| `OBD2_STEER_CAL` | junto a la base | archivo de calibración de la dirección |
| `OBD2_MAP_R` | `0` | `1` = también lee el PID `2201F0` |
| `BTN_NEXT_GPIO` / `BTN_PREV_GPIO` | — | solo Python: pines de los botones (con `gpiozero`) |
| `OBD2_FONT_SANS` / `OBD2_FONT_MONO` | automático | Python: familia de letra |
| `OBD2_FONT_SANS_FILE` / `OBD2_FONT_MONO_FILE` | automático | C++: archivo TTF |
| `OBD2_SNAPSHOT_DIR` | — | solo C++, para pruebas: guarda un PNG por vista y sale |

## ¿Python o C++?

Las dos leen igual de rápido: el límite es el ELM327 (o el protocolo KDS), no el lenguaje. Python tarda ~1–2 ms en dibujar un cuadro; la consulta a la moto, decenas de milisegundos.

La diferencia está en dibujar. Python usa el canvas de Tk, que dibuja con el CPU. C++ usa la tarjeta gráfica (OpenGL), y por eso hace 2.5× más cuadros por segundo con la mitad del CPU (tabla de arriba).

- **En la moto conviene C++:** la Raspberry Pi tiene mucho menos CPU que una Mac.
- **Python** sirve para probar cambios rápido, sin compilar.

Las dos escriben la misma base y sirven el mismo visor, así que puedes cambiar de una a otra sin perder datos.

## Estructura

```
python/analizador.py   versión Python (un solo archivo)
cpp/                   versión C++ (CMake)
web/index.html         visor web; lo sirven las dos versiones
docs/conexion.html     hoja de conexión
docs/cableado/         seis hojas de cableado, una por subsistema
cad/soporte_pantalla/  soporte impreso de la pantalla (Fusion, STL, STEP)
BOM.xlsx, BOM.csv      lista de materiales con precios y ligas
tools/pretest.py       pretest: ¿OBD2 estándar o KDS? (antes de comprar)
tools/arranque/        para que el tablero abra solo al prender la Pi
tools/revisar.py       revisa que las dos versiones funcionen, con el simulador
.github/workflows/     GitHub corre esa revisión cada vez que se sube algo
docs/*.png, *.jpg      capturas para este README
```

## Revisión automática

Cada vez que se sube algo, GitHub compila la versión C++ en una máquina ARM de 64 bits (como la Pi), corre las dos versiones con el simulador, revisa que tengan los mismos sensores y umbrales, y prueba el arranque automático. El resultado sale en la pestaña [Actions](https://github.com/Salvadrn/zx6r-Telemetria/actions), con las 5 vistas dibujadas a 1024 × 600 para descargar. No prueba nada de la moto: ni el ELM327, ni los botones, ni el sensor de dirección.

Para correrla en tu computadora, desde la raíz del repo:

```bash
python3 tools/revisar.py
```

## Pendientes e ideas

- Probar en la moto: la prueba de protocolo de la hoja de conexión.
- Si la ECU solo habla KDS, agregar el modo KDS (KWP2000, servicio `21 xx`) a las dos versiones.
- Confirmar cuál de los dos cables de comunicación del conector KDS es la línea K.
- Reemplazar "MAP derecho" por la presión atmosférica cuando se sepa el protocolo.
- Leer y borrar códigos de falla.
- Sincronizar las sesiones a la nube cuando la Pi esté en el WiFi de la casa.
- Probar en la Pi el arranque automático.
