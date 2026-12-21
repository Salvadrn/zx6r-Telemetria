#!/usr/bin/env bash
# Hace que el tablero abra solo al prender la Raspberry Pi (servicio de systemd del usuario, sin sudo).
#
#   tools/arranque/instalar.sh           lo instala; el tablero abre en el siguiente encendido
#   tools/arranque/instalar.sh quitar    lo quita
#
# Córrelo solo en la microSD de la moto.
set -eu

carpeta=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd "$carpeta/../.." && pwd)
servicio="$HOME/.config/systemd/user/zx6r.service"
config="$HOME/.config/zx6r.env"

if [ "$(id -u)" = 0 ]; then
  echo "Córrelo sin sudo: el tablero abre con tu usuario, no con root." >&2
  exit 1
fi
if ! systemctl --user show-environment > /dev/null 2>&1; then
  echo "Aquí no hay systemd de usuario. Córrelo en la Raspberry Pi, con tu sesión abierta." >&2
  exit 1
fi

case "${1:-}" in
  "") ;;
  quitar)
    systemctl --user disable --now zx6r.service 2> /dev/null || true
    rm -f "$servicio"
    systemctl --user daemon-reload
    echo "Listo: el tablero ya no abre solo. Tu configuración sigue en $config"
    exit 0
    ;;
  *)
    echo "Uso: $0 [quitar]" >&2
    exit 2
    ;;
esac

mkdir -p "$(dirname "$servicio")"
# Restart=on-failure: si la app se cae, vuelve a abrir en 2 s; si la cierras con Esc, se queda cerrada.
cat > "$servicio" << EOF
[Unit]
Description=Tablero de telemetría de la ZX-6R
StartLimitIntervalSec=0

[Service]
ExecStart=/bin/bash "$carpeta/tablero.sh"
EnvironmentFile=-%h/.config/zx6r.env
Restart=on-failure
RestartSec=2
TimeoutStopSec=5

[Install]
WantedBy=default.target
EOF

if [ ! -e "$config" ]; then
  cat > "$config" << 'EOF'
# Configuración del tablero cuando abre solo. Una variable por línea, sin «export» y con rutas completas (~ no sirve).
# Todas están en la tabla «Configuración» del README. Quita el # de la que quieras usar.
#OBD2_SIM=1
#OBD2_IP=192.168.0.10
#OBD2_DB=/media/usuario/USB/telemetria.db
EOF
fi

systemctl --user daemon-reload
systemctl --user enable zx6r.service

echo
if [ -x "$repo/cpp/build/zx6r" ]; then
  echo "✓ Va a abrir la versión C++."
else
  echo "✓ Va a abrir la versión Python, porque la de C++ no está compilada (paso 3 del README)."
fi
echo "✓ Configuración: $config"

# Avisos: lo que haría que no se vea el tablero. No cambio nada de esto, porque son ajustes de la Pi.
if ! grep -qs '^autologin-user=' /etc/lightdm/lightdm.conf; then
  echo "⚠ La Pi no entra sola al escritorio, así que el tablero no abriría hasta que inicies sesión."
  echo "  Actívalo en: sudo raspi-config → System Options"
fi
if grep -qs swayidle "$HOME/.config/labwc/autostart"; then
  echo "⚠ La pantalla se apaga a los 10 minutos sin tocar nada. Desactívalo con:"
  echo "  sudo raspi-config nonint do_blanking 1"
fi

echo
echo "Listo. Reinicia la Pi, o ábrelo ya con: systemctl --user start zx6r"
