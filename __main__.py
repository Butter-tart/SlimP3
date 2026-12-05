"""SlimP3 service entry point."""

import logging
import os
from pathlib import Path
import subprocess
import threading
import time

from .devices import ConsoleDisplay, Controller, Display
from .mpd import MPDClient, MPDError, fields
from .player import initialize_volume, perform, snapshot, sync_library
from .updates import UpdateChecker

LOG = logging.getLogger("slimp3")


def reconnect_audio(address):
    while True:
        try:
            info = subprocess.run(
                ["bluetoothctl", "info", address], capture_output=True, text=True, timeout=10
            )
            if info.returncode != 0:
                LOG.warning("Bluetooth device info failed: %s", info.stderr.strip() or info.stdout.strip())
            elif "Connected: yes" not in info.stdout:
                result = subprocess.run(
                    ["bluetoothctl", "connect", address], capture_output=True, text=True, timeout=20
                )
                if result.returncode != 0 or "Failed to connect" in result.stdout:
                    LOG.warning("Bluetooth connection failed: %s", result.stderr.strip() or result.stdout.strip())
                else:
                    LOG.info("Bluetooth connection requested for %s", address)
        except (OSError, subprocess.TimeoutExpired) as exc:
            LOG.warning("Bluetooth reconnect failed: %s", exc)
        time.sleep(30)


def run():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    display = ConsoleDisplay() if os.environ.get("SLIMP3_DISPLAY") == "console" else Display()
    controller = Controller(os.environ.get("SLIMP3_CONTROLLER", "8BitDo"))
    address = os.environ.get("SLIMP3_HEADPHONES", "").strip()
    if address:
        threading.Thread(target=reconnect_audio, args=(address,), daemon=True).start()
    updates = UpdateChecker()
    threading.Thread(target=updates.run, daemon=True, name="update-check").start()
    client = MPDClient()
    connected = False
    scan_pending = False
    last_scan = 0
    last_snapshot = 0
    try:
        while True:
            try:
                if not connected:
                    client.connect()
                    initialize_volume(client, Path.home() / ".local/share/slimp3/volume-initialized")
                    connected = True
                    last_scan = 0
                    scan_pending = False
                    LOG.info("Connected to MPD")
                now = time.monotonic()
                if not scan_pending and (last_scan == 0 or now - last_scan >= 90):
                    client.command("update")
                    scan_pending = True
                    last_scan = now
                if scan_pending and "updating_db" not in fields(client.command("status")):
                    LOG.info("Library synchronized: %d tracks in queue", sync_library(client))
                    scan_pending = False
                for action in controller.poll():
                    if action == "shutdown":
                        LOG.info("Shutdown requested")
                        subprocess.run(["sudo", "-n", "/usr/bin/systemctl", "poweroff"], check=True, timeout=10)
                    else:
                        perform(client, action)
                    last_snapshot = 0
                if now - last_snapshot >= 2:
                    data = snapshot(client)
                    data["update_available"] = updates.available()
                    display.draw(data)
                    last_snapshot = now
                time.sleep(0.2)
            except (OSError, ConnectionError, MPDError, ValueError, subprocess.SubprocessError) as exc:
                LOG.error("Player operation failed: %s", exc)
                client.close()
                connected = False
                time.sleep(3)
    finally:
        client.close()
        display.close()


if __name__ == "__main__":
    run()
