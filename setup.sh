#!/bin/bash
set -euo pipefail

CONFIG="$HOME/.config/slimp3"
MUSIC="$HOME/Music/SlimP3"
USER_NAME="$(id -un)"

if [ ! -f "$CONFIG/env" ]; then
    echo "Run 'bash install.sh' before setting up Bluetooth or music sharing." >&2
    exit 1
fi

ask_yes() {
    local answer
    while true; do
        read -r -p "$1 [y/N] " answer
        case "$answer" in
            [yY]|[yY][eE][sS]) return 0 ;;
            ""|[nN]|[nN][oO]) return 1 ;;
            *) echo "Please enter y or n." ;;
        esac
    done
}

setup_bluetooth() {
    echo
    echo "Put your headphones or controller into pairing mode."
    echo "Use D-input mode on the controller. In bluetoothctl, enter:"
    echo "  power on"
    echo "  agent on"
    echo "  default-agent"
    echo "  scan on"
    echo "Then, for each device, use its address in these commands:"
    echo "  scan off"
    echo "  pair AA:BB:CC:DD:EE:FF"
    echo "  trust AA:BB:CC:DD:EE:FF"
    echo "  connect AA:BB:CC:DD:EE:FF"
    echo "Use 'scan on' again for the second device. Enter 'exit' when done."
    echo "Accept any pairing prompts in bluetoothctl."
    read -r -p "Press Enter to open bluetoothctl, or Ctrl+C to cancel. " _
    bluetoothctl

    echo
    echo "Enter the HEADPHONES' Bluetooth address to enable automatic reconnection."
    echo "Leave blank to keep the current setting."
    local address info count
    while true; do
        read -r -p "Headphones address: " address
        if [ -z "$address" ]; then
            return
        fi
        if [[ ! "$address" =~ ^([[:xdigit:]]{2}:){5}[[:xdigit:]]{2}$ ]]; then
            echo "Use an address like AA:BB:CC:DD:EE:FF."
            continue
        fi
        if ! info="$(bluetoothctl info "$address")"; then
            echo "Could not read that Bluetooth device. Pair it first, or leave this blank."
            continue
        fi
        if ! grep -Eq '^[[:space:]]*Paired: yes' <<< "$info"; then
            echo "That device is not paired. Pair it first, or leave this blank."
            continue
        fi
        if ! grep -Eq '^[[:space:]]*Trusted: yes' <<< "$info"; then
            echo "That device is not trusted. Run 'trust $address' in bluetoothctl first."
            continue
        fi
        count="$(grep -c '^SLIMP3_HEADPHONES=' "$CONFIG/env" || true)"
        if [ "$count" != 1 ]; then
            echo "Expected exactly one SLIMP3_HEADPHONES line in $CONFIG/env; edit it manually." >&2
            return 1
        fi
        sed -i "s/^SLIMP3_HEADPHONES=.*/SLIMP3_HEADPHONES=$address/" "$CONFIG/env"
        echo "Headphone reconnection configured. Restart SlimP3 after reboot if you change this later:"
        echo "  systemctl --user restart slimp3"
        return
    done
}

setup_share() {
    local current candidate
    if [[ ! "$USER_NAME" =~ ^[a-z_][a-z0-9_-]*\$?$ ]]; then
        echo "The Linux username contains characters this setup cannot safely add to Samba." >&2
        return 1
    fi
    if [[ ! "$MUSIC" =~ ^/[a-zA-Z0-9_./-]+$ ]]; then
        echo "The music path contains characters this setup cannot safely add to Samba." >&2
        return 1
    fi
    if ! current="$(sudo testparm -s 2>/dev/null)"; then
        echo "Samba configuration could not be read; run 'sudo testparm' to diagnose it." >&2
        return 1
    fi
    if grep -Eiq '^[[:space:]]*\[SlimP3\][[:space:]]*$' <<< "$current"; then
        echo "A SlimP3 Samba share already exists. It was not changed."
        echo "Check it with: sudo testparm -s --section-name=SlimP3"
        return
    fi
    candidate="$(mktemp)"
    if ! sudo cat /etc/samba/smb.conf > "$candidate"; then
        rm -f "$candidate"
        echo "Could not read /etc/samba/smb.conf." >&2
        return 1
    fi
    cat >> "$candidate" <<EOF

[SlimP3]
   path = $MUSIC
   valid users = $USER_NAME
   read only = no
   browseable = yes
   guest ok = no
EOF
    if ! testparm -s "$candidate" >/dev/null; then
        rm -f "$candidate"
        echo "The proposed Samba configuration failed validation; nothing was changed." >&2
        return 1
    fi
    rm -f "$candidate"
    echo "Choose a Samba password when prompted:"
    sudo smbpasswd -a "$USER_NAME"
    sudo tee -a /etc/samba/smb.conf >/dev/null <<EOF

[SlimP3]
   path = $MUSIC
   valid users = $USER_NAME
   read only = no
   browseable = yes
   guest ok = no
EOF
    sudo systemctl enable --now smbd
    sudo systemctl restart smbd
    echo "Share enabled. Connect as $USER_NAME using the Samba password."
    echo "Windows: \\\\$(hostname)\\SlimP3"
    echo "Pi addresses: $(hostname -I)"
}

echo "SlimP3 guided setup"
echo "Both steps are optional. Run 'bash setup.sh' again whenever you need them."
if ask_yes "Pair Bluetooth devices now?"; then
    setup_bluetooth
fi
echo
echo "Wi-Fi sharing enables a password-protected Samba share on your local network."
echo "For a new share, you will set or replace the Samba password for $USER_NAME."
echo "Use only on a trusted network; do not expose Samba to the internet."
if ask_yes "Set up Wi-Fi music sharing now?"; then
    setup_share
fi
echo
echo "Setup finished. See README.md for controls and troubleshooting."
