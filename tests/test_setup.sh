#!/bin/bash
set -euo pipefail

PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
cleanup() {
    rm -f "$WORK/bin/id" "$WORK/bin/bluetoothctl" "$WORK/bin/sudo" \
        "$WORK/bin/testparm" "$WORK/bin/hostname" "$WORK/smb.conf" \
        "$WORK/log" "$WORK/output" "$WORK/home/.config/slimp3/env"
    rmdir "$WORK/bin" "$WORK/home/.config/slimp3" "$WORK/home/.config" \
        "$WORK/home/Music/SlimP3" "$WORK/home/Music" "$WORK/home" "$WORK"
}
trap cleanup EXIT
mkdir -p "$WORK/bin" "$WORK/home/.config/slimp3" "$WORK/home/Music/SlimP3"
export HOME="$WORK/home" PATH="$WORK/bin:$PATH" FAKE_WORK="$WORK"
printf 'SLIMP3_HEADPHONES=\nSLIMP3_DISPLAY=console\n' > "$HOME/.config/slimp3/env"
printf '[global]\n   workgroup = WORKGROUP\n' > "$WORK/smb.conf"
: > "$WORK/log"

cat > "$WORK/bin/id" <<'EOF'
#!/bin/bash
echo piuser
EOF
cat > "$WORK/bin/bluetoothctl" <<'EOF'
#!/bin/bash
if [ "${1:-}" = info ]; then
    if [ "$2" = "AA:BB:CC:DD:EE:FF" ]; then
        printf 'Device %s Headphones\n\tPaired: yes\n\tTrusted: yes\n' "$2"
    else
        printf 'Device %s Unknown\n\tPaired: no\n' "$2"
    fi
fi
EOF
cat > "$WORK/bin/testparm" <<'EOF'
#!/bin/bash
if [ "$#" -gt 1 ]; then
    if [ "${FAKE_BAD_CONFIG:-}" = 1 ]; then exit 1; fi
    cat "$2"
else
    cat "$FAKE_WORK/smb.conf"
fi
EOF
cat > "$WORK/bin/hostname" <<'EOF'
#!/bin/bash
if [ "${1:-}" = "-I" ]; then echo 192.0.2.1; else echo slimp3; fi
EOF
cat > "$WORK/bin/sudo" <<'EOF'
#!/bin/bash
set -e
printf '%s\n' "$*" >> "$FAKE_WORK/log"
case "$1" in
    testparm) shift; testparm "$@" ;;
    cat) cat "$FAKE_WORK/smb.conf" ;;
    tee) cat >> "$FAKE_WORK/smb.conf" ;;
    smbpasswd) [ "${FAKE_BAD_PASSWORD:-}" != 1 ] ;;
    systemctl) ;;
    *) echo "Unexpected sudo command: $*" >&2; exit 1 ;;
esac
EOF
chmod +x "$WORK/bin/id" "$WORK/bin/bluetoothctl" "$WORK/bin/sudo" \
    "$WORK/bin/testparm" "$WORK/bin/hostname"

printf 'y\n\ninvalid\n11:22:33:44:55:66\nAA:BB:CC:DD:EE:FF\ny\n' |
    bash "$PROJECT/setup.sh" > "$WORK/output"
grep -q '^SLIMP3_HEADPHONES=AA:BB:CC:DD:EE:FF$' "$HOME/.config/slimp3/env"
grep -q 'not paired' "$WORK/output"
grep -q "path = $HOME/Music/SlimP3" "$WORK/smb.conf"
grep -q 'valid users = piuser' "$WORK/smb.conf"
grep -q 'guest ok = no' "$WORK/smb.conf"
grep -q '^smbpasswd -a piuser$' "$WORK/log"
grep -q '^systemctl restart smbd$' "$WORK/log"

printf 'n\ny\n' | bash "$PROJECT/setup.sh" > "$WORK/output"
grep -q 'already exists' "$WORK/output"
[ "$(grep -c '^\[SlimP3\]$' "$WORK/smb.conf")" = 1 ]
[ "$(grep -c '^smbpasswd -a piuser$' "$WORK/log")" = 1 ]

printf 'n\nn\n' | bash "$PROJECT/setup.sh" > "$WORK/output"
[ "$(grep -c '^\[SlimP3\]$' "$WORK/smb.conf")" = 1 ]

printf '[global]\n   workgroup = WORKGROUP\n' > "$WORK/smb.conf"
if printf 'n\ny\n' | FAKE_BAD_CONFIG=1 bash "$PROJECT/setup.sh" > "$WORK/output" 2>&1; then
    echo "Invalid Samba configuration was accepted" >&2
    exit 1
fi
! grep -q '^\[SlimP3\]$' "$WORK/smb.conf"
[ "$(grep -c '^smbpasswd -a piuser$' "$WORK/log")" = 1 ]

if printf 'n\ny\n' | FAKE_BAD_PASSWORD=1 bash "$PROJECT/setup.sh" > "$WORK/output" 2>&1; then
    echo "Failed Samba password setup was accepted" >&2
    exit 1
fi
! grep -q '^\[SlimP3\]$' "$WORK/smb.conf"
echo "Guided setup tests passed"
