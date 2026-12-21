#!/usr/bin/env bash
# Abre el tablero al prender la Pi. Lo llama el servicio que instala instalar.sh; también se puede correr a mano.
#
# Espera a que el escritorio tenga pantalla (y a la memoria USB, si la base va ahí) y abre la versión C++.
# Si no está compilada, abre la de Python. La configuración va en ~/.config/zx6r.env.
set -u

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
ESPERA_PANTALLA_S=60
ESPERA_USB_S=20

# Las dos versiones dibujan por X11 (en Wayland, por XWayland). Sirve la pantalla de este usuario o la de root (Xorg),
# no la de la ventana de inicio de sesión, que es de otro usuario.
busca_pantalla() {
  local s dueno
  for s in /tmp/.X11-unix/X*; do
    [ -S "$s" ] || continue
    dueno=$(stat -c %u "$s") || continue
    if [ "$dueno" = "$(id -u)" ] || [ "$dueno" = 0 ]; then
      echo ":${s##*/X}"
      return 0
    fi
  done
  return 1
}

# ¿La carpeta de la base ya está en la USB? Sube hasta una carpeta que exista y ve en qué disco está.
usb_montada() {
  local d
  d=$(dirname "$1")
  while [ ! -d "$d" ]; do d=$(dirname "$d"); done
  [ "$(stat -c %m "$d")" != / ]
}

if [ "${OBD2_HEADLESS:-0}" != 1 ] && [ -z "${DISPLAY:-}" ]; then
  for ((i = 0; i < ESPERA_PANTALLA_S * 2; i++)); do
    if DISPLAY=$(busca_pantalla); then break; fi
    sleep 0.5
  done
  if [ -n "$DISPLAY" ]; then
    export DISPLAY
    echo "[arranque] Pantalla $DISPLAY"
  else
    unset DISPLAY
    export OBD2_HEADLESS=1
    echo "[arranque] No apareció la pantalla en $ESPERA_PANTALLA_S s: sigo sin ella (lee, guarda y sirve la web)"
  fi
fi

# Con la USB sin montar, la app crearía esa carpeta en la microSD y con la raíz de solo lectura esos datos se pierden.
case "${OBD2_DB:-}" in
  /media/* | /mnt/*)
    for ((i = 0; i < ESPERA_USB_S * 2; i++)); do
      if usb_montada "$OBD2_DB"; then break; fi
      sleep 0.5
    done
    if ! usb_montada "$OBD2_DB"; then
      echo "[arranque] No está la USB de $OBD2_DB: guardo en ~/obd2_logs"
      unset OBD2_DB
    fi
    ;;
esac

if [ -x "$repo/cpp/build/zx6r" ]; then
  echo "[arranque] Versión C++"
  exec "$repo/cpp/build/zx6r"
fi
echo "[arranque] La versión C++ no está compilada: abro la de Python"
exec python3 -u "$repo/python/analizador.py"
