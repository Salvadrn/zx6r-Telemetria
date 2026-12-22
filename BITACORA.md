# Bitácora de cambios

Cada cambio al repo, con el porqué. La entrada más nueva va hasta arriba. Las reglas están en [CLAUDE.md](CLAUDE.md).

Formato de cada entrada:

```
## AAAA-MM-DD · Título corto
- **Dónde:** qué computadora o sesión
- **Qué:** lo que se hizo (archivos, ramas, comandos)
- **Por qué:** la razón
- **Pendiente:** lo que falta, si algo
```

---

## 2026-12-21 · Revisión del repo: no quedó nada suelto
- **Dónde:** PC con Windows, en `main`. No se cambió ningún archivo, solo esta bitácora.
- **Qué se revisó:**
  - Ligas entre archivos en todos los `.html` y `.md`: ninguna rota.
  - Menciones de la pantalla vieja (touch, micro-USB, ELNONE): ya no queda ninguna.
  - `BOM.xlsx` contra `BOM.csv`: los mismos artículos y subtotales, y el mismo total de fases 1 + 2 ($8,210.31).
- **Por qué:** el dueño preguntó si faltaba algo más.
- **Lo que falta no se puede hacer desde el repo:**
  - Instalar y probar el arranque automático en la Pi.
  - Correr la prueba de 5 minutos en la moto. Con ese resultado se programa el modo KDS y los códigos de falla.
  - Que el dueño diga a dónde subir las sesiones (nube).
  - Las mediciones marcadas «por confirmar» en las hojas (multímetro, vernier).

## 2026-12-20 · Arranque automático, revisión en GitHub y dos textos corregidos
- **Dónde:** PC con Windows, rama `arranque-y-revision`. Al terminar se pasó a `main` sin merge commit, se subió y se borró la rama.
- **Qué:**
  - `tools/arranque/instalar.sh` y `tools/arranque/tablero.sh`: hacen que el tablero abra solo al prender la Pi. Es un servicio de systemd del usuario, sin sudo. La configuración va en `~/.config/zx6r.env`.
  - `tools/revisar.py`: abre la app con el simulador y le pide datos por la web como lo haría el celular. También compara los sensores, rangos y umbrales de Python y C++.
  - `.github/workflows/revision.yml`: GitHub corre esa revisión en cada push, compila C++ en una máquina ARM, dibuja las 5 vistas a 1024 × 600 y prueba el arranque automático.
  - `docs/conexion.html`: el agujero de los botones Langir es de 16 mm, no de 19 (resuelve el pendiente de la entrada del 19).
  - `README.md`: el repo es público y se baja con `git clone`, sin cuenta. Secciones nuevas del arranque y de la revisión.
- **Por qué:** se buscó qué faltaba en el proyecto y el dueño aprobó estas tres cosas. El README tenía el arranque como pendiente, y el repo no tenía ninguna prueba: un cambio podía romper una de las dos versiones sin que nadie lo notara.
- **Decisiones del arranque:**
  - Espera la pantalla antes de abrir, porque la versión C++ sin pantalla se queda leyendo sin mostrar nada y no lo vuelve a intentar.
  - No depende de `graphical-session.target`: labwc, el escritorio de la Pi, no lo activa por su cuenta.
  - Si la base va en una USB que no está montada, espera 20 s y luego guarda en `~/obd2_logs`. Sin eso, la app crearía la carpeta de la USB en la microSD.
  - Se reabre solo si se cae. Si se cierra con Esc, se queda cerrado.
- **Cómo se revisó:** la corrida de GitHub pasó completa (https://github.com/Salvadrn/zx6r-Telemetria/actions/runs/50714559148). En su registro se ve que esperó la pantalla, abrió C++ y volvió a abrir después de tumbarlo a propósito. `revisar.py` también se probó con la app descompuesta a propósito, y falló como debía.
- **Pendiente:**
  - Probar el arranque en la Pi, con su escritorio y la pantalla de verdad. En GitHub la pantalla es virtual y no hay escritorio.
  - No se probó con una USB puesta, ni cerrando con Esc, ni abriendo la versión Python desde el servicio.
  - Quedan para después de la prueba de 5 minutos en la moto: el modo KDS y los códigos de falla. Subir las sesiones a la nube espera que el dueño diga a dónde.

## 2026-12-19 · Regla nueva: al terminar, todo se sube a `main`
- **Dónde:** PC con Windows.
- **Qué:** en `CLAUDE.md`, «Pregunta antes de hacer push» cambió por «al terminar un encargo, pasa la rama de trabajo a `main` y súbela a GitHub sin preguntar». Después se pasó la rama `hojas-newhaven` a `main` sin merge commit (fast-forward: `main` no tenía cambios nuevos), se borró la rama y se subió `main` a GitHub con este registro incluido. Así queda resuelto el pendiente de subir las hojas de la entrada de abajo.
- **Por qué:** el dueño lo pidió: siempre que se termine algo, se sube a `main`, y él avisa cuando haya una excepción.

## 2026-12-19 · Hojas de cableado al día con la pantalla Newhaven
- **Dónde:** PC con Windows, rama `hojas-newhaven` (todavía sin subir).
- **Qué:** se actualizaron 4 hojas, con un commit por hoja:
  - `docs/cableado/3-pantalla.html`: la Newhaven NHD-7.0-HDMI-HR-RSXP en lugar de la pantalla genérica con touch. La sección 3 («los tres patrones de USB») ahora explica la clavija de barril, el adaptador HDMI a 90°, los cinchos y el jack del DROK. Cuentas con 1.2–1.5 A y prueba de 5.0 V o más en la clavija con la imagen encendida.
  - `docs/cableado/1-alimentacion.html`: el segundo par va a la clavija de la pantalla; uso normal de 0.9–1.1 A a 12.5 V (antes 0.6–0.76 A); un paso para tapar el jack del DROK; la caída de voltaje hasta la pantalla.
  - `docs/cableado/0-sistema.html`: el tramo D es de 18 AWG hasta la clavija, E2 lleva el adaptador a 90° y el total queda en 4.5 A de 6 A (antes 3.9 A).
  - `docs/conexion.html`: la lista de compras queda igual al `BOM.csv` del 17. Entran la Newhaven ($1,960.26), la clavija, el adaptador HDMI y la tornillería del soporte (estos tres sin precio). Sale el cable micro-USB ELNONE. Fase 1 + 2 = $8,210.31, igual que el README. El OBDLink pasa a ser el n.º 26.
- **Por qué:** el 2026-12-17 se eligió la Newhaven y se cambió el BOM, pero las hojas eran del 14 y seguían con una pantalla alimentada por micro-USB o USB-C. El dueño pidió ponerlas al día.
- **Lo que salió al rehacer las cuentas:**
  - La Newhaven pide de 5.0 a 7.0 V y el DROK da 5.2 V nominales (5.0–5.3 V según su ficha). Con 1 m de par se pierden ~0.08 V a 1.5 A, más los contactos: hay que medir 5.0 V o más en la clavija con la imagen encendida.
  - El jack redondo del DROK es su entrada de 12 V y es de 5.5 × 2.1 mm, igual que la clavija de la pantalla: va tapado.
  - En papel, con `usb_max_current_enable=1`, la Pi a 5 A más la pantalla a 1.5 A suman 6.5 A, más que los 6 A del DROK. En la práctica no se llega, porque de los USB de la Pi solo cuelgan la memoria y el ventilador. Las hojas ahora dicen que no se le conecte nada más a esos USB.
- **Cómo se revisó:** se abrieron las 4 hojas en el navegador. Ningún texto nuevo se sale de los dibujos ni se encima con otro, y la lista de compras suma $462.59 + $7,747.72 = $8,210.31.
- **Ojo:** los datos de la Newhaven (voltaje, corriente, brillo, temperatura) salen del README del soporte y del BOM; no se abrió su hoja de datos.
- **Pendiente:**
  - Pasar la rama `hojas-newhaven` a `main` y subirla a GitHub.
  - En `docs/conexion.html`, el renglón 16 de la lista de compras (botones Langir) todavía dice «agujero de 19 mm»; el BOM y el resto de las hojas dicen 16 mm. No se cambió porque no era parte de este encargo.

## 2026-12-19 · Bitácora e instrucciones pasadas a `main` y subidas a GitHub
- **Dónde:** PC con Windows.
- **Qué:** se pasó la rama `bitacora` a `main` sin merge commit (fast-forward: `main` no tenía cambios nuevos), se borró la rama `bitacora`, que ya no hacía falta, y se subió `main` a GitHub con este registro incluido.
- **Por qué:** el dueño lo pidió, para que las sesiones de la Mac también vean `CLAUDE.md` y esta bitácora. En la Mac, haz `git pull` antes de trabajar.

## 2026-12-19 · Se empezó la bitácora y las instrucciones para Claude
- **Dónde:** PC con Windows, rama `bitacora`.
- **Qué:** se agregaron `CLAUDE.md` (reglas para Claude) y este archivo, `BITACORA.md`.
- **Por qué:** el dueño trabaja con Claude en varias sesiones y en dos computadoras, y quiere que todas sepan qué se modificó y por qué.

## 2026-12-19 · Repo clonado en la PC con Windows
- **Dónde:** PC con Windows.
- **Qué:** se clonó el repo en `C:\Users\Marti\OneDrive\Escritorio\zx6r-Telemetria`, al día con `main` (último commit `ed90931`). Esa carpeta ya existía, pero vacía: eran carpetas sueltas de un clonado que falló el 2026-12-17, sin ningún archivo, y se borraron antes de clonar.
- **Por qué:** el dueño va a trabajar el repo desde esta PC.
- **Ojo:** en esta PC hay otra copia, vieja, en `C:\Users\Marti\GitHub\zx6r-Telemetria` (13 commits atrás, sin cambios propios). Se dejó como estaba; la que se usa es la del Escritorio.
