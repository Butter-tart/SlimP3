#!/bin/bash
set -euo pipefail

if [ "$(id -u)" -eq 0 ]; then
    echo "Run this script as your regular Pi user, not root." >&2
    exit 1
fi

PROJECT="$(cd "$(dirname "$0")" && pwd)"
case "$PROJECT$HOME" in
    *[!a-zA-Z0-9_./-]*)
        echo "For installation, the project and home paths must contain only letters, numbers, /, _, . or -." >&2
        exit 1
        ;;
esac

CONFIG="$HOME/.config/slimp3"
DATA="$HOME/.local/share/slimp3"
UNITS="$HOME/.config/systemd/user"
PACKAGE="$DATA/python/slimp3"
mkdir -p "$CONFIG" "$DATA" "$UNITS" "$HOME/Music/SlimP3" "$DATA/playlists" "$DATA/python"

# The checkout can have any name, but Python must import it as "slimp3".
if [ -L "$PACKAGE" ]; then
    if [ "$(readlink -f "$PACKAGE")" != "$PROJECT" ]; then
        echo "$PACKAGE already points to a different project; inspect it before installing." >&2
        exit 1
    fi
elif [ -e "$PACKAGE" ]; then
    echo "$PACKAGE already exists; inspect it before installing." >&2
    exit 1
else
    ln -s "$PROJECT" "$PACKAGE"
fi

echo "Installing Raspberry Pi OS packages (sudo password may be required)..."
sudo apt-get update
sudo apt-get install -y --no-install-recommends mpd mpc python3-evdev python3-pil python3-spidev \
    python3-gpiozero python3-rpi.gpio fonts-dejavu-core git bluez \
    pipewire pipewire-pulse wireplumber libspa-0.2-bluetooth samba
sudo usermod -a -G input,gpio,spi "$USER"
sudo raspi-config nonint do_spi 0
sudo loginctl enable-linger "$USER"

if [ ! -e "$DATA/e-Paper" ]; then
    git clone --depth 1 https://github.com/waveshareteam/e-Paper.git "$DATA/e-Paper"
fi
DRIVER="$DATA/e-Paper/RaspberryPi_JetsonNano/python/lib"
if [ ! -f "$DRIVER/waveshare_epd/epd2in13_V4.py" ]; then
    echo "Waveshare V4 driver not found at $DRIVER. Inspect or remove the existing checkout and retry." >&2
    exit 1
fi

if [ ! -f "$CONFIG/mpd.conf" ]; then
    cat > "$CONFIG/mpd.conf" <<EOF
music_directory "$HOME/Music/SlimP3"
playlist_directory "$DATA/playlists"
db_file "$DATA/database"
state_file "$DATA/state"
sticker_file "$DATA/sticker.sql"
bind_to_address "127.0.0.1"
port "16600"
restore_paused "yes"
audio_output {
    type "pulse"
    name "Bluetooth headphones"
    mixer_type "software"
}
EOF
fi

if [ ! -f "$CONFIG/env" ]; then
    cat > "$CONFIG/env" <<EOF
# Set the Bluetooth address after pairing, e.g. AA:BB:CC:DD:EE:FF
SLIMP3_HEADPHONES=
# Case-insensitive substring in the controller's Linux input device name.
SLIMP3_CONTROLLER=8BitDo
# Set to console to run without the display.
SLIMP3_DISPLAY=epaper
EOF
fi

cat > "$UNITS/slimp3-mpd.service" <<EOF
[Unit]
Description=SlimP3 music daemon
After=pipewire-pulse.service
Wants=pipewire-pulse.service

[Service]
ExecStart=/usr/bin/mpd --no-daemon $CONFIG/mpd.conf
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOF

cat > "$UNITS/slimp3.service" <<EOF
[Unit]
Description=SlimP3 player
After=slimp3-mpd.service bluetooth.service
Wants=slimp3-mpd.service

[Service]
WorkingDirectory=$DATA/python
Environment=PYTHONPATH=$DRIVER
EnvironmentFile=$CONFIG/env
ExecStart=/usr/bin/python3 -m slimp3
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable pipewire.service pipewire-pulse.service wireplumber.service
systemctl --user enable slimp3-mpd.service slimp3.service
echo
echo "Core installation complete."
echo "Existing SlimP3 MPD and environment configuration files were preserved."
if [ -t 0 ]; then
    bash "$PROJECT/setup.sh"
else
    echo "Interactive setup skipped. Run 'bash setup.sh' later to configure Bluetooth and music sharing."
fi
echo
echo "Reboot with 'sudo reboot' for SPI and group permissions."
