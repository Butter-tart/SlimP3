#!/bin/bash
set -euo pipefail

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
cleanup() {
    rm -f "$WORK/bin/id" "$WORK/bin/sudo" "$WORK/bin/systemctl" "$WORK/bin/git" \
        "$WORK/bin/ln" "$WORK/bin/readlink" \
        "$WORK/output" "$WORK/sudo-log" "$HOME/.local/share/slimp3/python/slimp3" \
        "$HOME/.local/share/slimp3/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd/epd2in13_V4.py" \
        "$HOME/.config/slimp3/env" "$HOME/.config/slimp3/mpd.conf" \
        "$HOME/.config/systemd/user/slimp3.service" "$HOME/.config/systemd/user/slimp3-mpd.service"
    rmdir "$HOME/.local/share/slimp3/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd" \
        "$HOME/.local/share/slimp3/e-Paper/RaspberryPi_JetsonNano/python/lib" \
        "$HOME/.local/share/slimp3/e-Paper/RaspberryPi_JetsonNano/python" \
        "$HOME/.local/share/slimp3/e-Paper/RaspberryPi_JetsonNano" \
        "$HOME/.local/share/slimp3/e-Paper" "$HOME/.local/share/slimp3/playlists" \
        "$HOME/.local/share/slimp3/python" "$HOME/.local/share/slimp3" \
        "$HOME/.local/share" "$HOME/.local" "$HOME/.config/slimp3" \
        "$HOME/.config/systemd/user" "$HOME/.config/systemd" "$HOME/.config" \
        "$HOME/Music/SlimP3" "$HOME/Music" "$HOME" "$WORK/bin" "$WORK" 2>/dev/null || true
}
trap cleanup EXIT
mkdir -p "$WORK/bin" "$WORK/home"
export HOME="$WORK/home" PATH="$WORK/bin:$PATH" USER=piuser
export TEST_SUDO_LOG="$WORK/sudo-log"

cat > "$WORK/bin/id" <<'EOF'
#!/bin/bash
if [ "$1" = "-u" ]; then echo 1000; else echo piuser; fi
EOF
cat > "$WORK/bin/sudo" <<'EOF'
#!/bin/bash
printf '%s\n' "$*" >> "$TEST_SUDO_LOG"
exit 0
EOF
cat > "$WORK/bin/systemctl" <<'EOF'
#!/bin/bash
exit 0
EOF
cat > "$WORK/bin/git" <<'EOF'
#!/bin/bash
if [ "$1" = "clone" ]; then
    mkdir -p "$5/RaspberryPi_JetsonNano/python/lib/waveshare_epd"
    touch "$5/RaspberryPi_JetsonNano/python/lib/waveshare_epd/epd2in13_V4.py"
else
    echo "Unexpected git command: $*" >&2
    exit 1
fi
EOF
cat > "$WORK/bin/ln" <<'EOF'
#!/bin/bash
[ "$1" = "-s" ]
printf '%s\n' "$2" > "$3"
EOF
cat > "$WORK/bin/readlink" <<'EOF'
#!/bin/bash
[ "$1" = "-f" ]
cat "$2"
EOF
chmod +x "$WORK/bin/id" "$WORK/bin/sudo" "$WORK/bin/systemctl" "$WORK/bin/git" \
    "$WORK/bin/ln" "$WORK/bin/readlink"

bash "$PROJECT/install.sh" > "$WORK/output"
LINK="$HOME/.local/share/slimp3/python/slimp3"
[ "$(readlink -f "$LINK")" = "$PROJECT" ]
grep -q "^WorkingDirectory=$HOME/.local/share/slimp3/python$" \
    "$HOME/.config/systemd/user/slimp3.service"
grep -q '^ExecStart=/usr/bin/python3 -m slimp3$' "$HOME/.config/systemd/user/slimp3.service"
grep -q '^apt-get install -y --no-install-recommends mpd mpc ' "$WORK/sudo-log"
echo "Installer package path tests passed"
