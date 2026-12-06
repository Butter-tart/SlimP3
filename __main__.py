"""SlimP3 service entry point."""

import logging
import os
from pathlib import Path
import subprocess
import threading
import time

from .audiobook import AudiobookLibrary, AudiobookPlayer
from .devices import ConsoleDisplay, Controller, Display
from .listening_companion import (
    CompanionState, CompanionTracker, ListenDatabase, estimate_energy_level
)
from .menu import Menu
from .mpd import MPDClient, MPDError, fields
from .player import initialize_volume, perform, snapshot, sync_library
from .updates import UpdateChecker
from .auto_updater import AutoUpdater
from .song_library import SongLibrary

LOG = logging.getLogger("slimp3")


def unavailable_music():
    return {"state": "unavailable", "title": "MPD unavailable", "artist": "",
            "album": "", "volume": "-1", "shuffle": False, "repeat": False}


class HeadphoneStatus:
    def __init__(self, value):
        self.value = value
        self.lock = threading.Lock()

    def set(self, value):
        with self.lock:
            self.value = value

    def get(self):
        with self.lock:
            return self.value


def reconnect_audio(address, status):
    while True:
        try:
            info = subprocess.run(
                ["bluetoothctl", "info", address], capture_output=True, text=True, timeout=10
            )
            if info.returncode != 0:
                status.set("Unavailable")
                LOG.warning("Bluetooth device info failed: %s", info.stderr.strip() or info.stdout.strip())
            elif "Connected: yes" not in info.stdout:
                status.set("Disconnected")
                result = subprocess.run(
                    ["bluetoothctl", "connect", address], capture_output=True, text=True, timeout=20
                )
                if result.returncode != 0 or "Failed to connect" in result.stdout:
                    LOG.warning("Bluetooth connection failed: %s", result.stderr.strip() or result.stdout.strip())
                else:
                    LOG.info("Bluetooth connection requested for %s", address)
            else:
                status.set("Connected")
        except (OSError, subprocess.TimeoutExpired) as exc:
            status.set("Unavailable")
            LOG.warning("Bluetooth reconnect failed: %s", exc)
        time.sleep(30)


def run():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    display = ConsoleDisplay() if os.environ.get("SLIMP3_DISPLAY") == "console" else Display()
    controller = Controller(os.environ.get("SLIMP3_CONTROLLER", "8BitDo"))
    address = os.environ.get("SLIMP3_HEADPHONES", "").strip()
    headphones = HeadphoneStatus("Checking" if address else "Not configured")
    if address:
        threading.Thread(target=reconnect_audio, args=(address, headphones), daemon=True).start()
    
    # Initialize update checker and auto-updater
    updates = UpdateChecker()
    threading.Thread(target=updates.run, daemon=True, name="update-check").start()
    
    auto_updater = AutoUpdater(auto_install=False, check_interval=6*60*60)
    threading.Thread(target=auto_updater.run, daemon=True, name="auto-updater").start()
    
    # Initialize listening companion
    listen_database = ListenDatabase()
    companion_state = CompanionState(listen_database)
    companion_tracker = CompanionTracker(listen_database)
    
    client = MPDClient()
    audiobook_library = AudiobookLibrary()
    audiobook_player = AudiobookPlayer(audiobook_library, client)
    song_library = None  # Will be initialized after client connects
    menu = Menu(audiobook_player, companion_state, auto_updater, song_library)
    connected = False
    scan_pending = False
    last_scan = 0
    last_snapshot = 0
    next_connect = 0
    music = unavailable_music()
    try:
        while True:
            now = time.monotonic()
            try:
                if not connected and now >= next_connect:
                    client.connect()
                    initialize_volume(client, Path.home() / ".local/share/slimp3/volume-initialized")
                    connected = True
                    last_scan = 0
                    scan_pending = False
                    # Initialize song library after connection
                    song_library = SongLibrary(client)
                    menu.song_library = song_library
                    LOG.info("Connected to MPD")
                if connected and not scan_pending and (last_scan == 0 or now - last_scan >= 90):
                    client.command("update")
                    scan_pending = True
                    last_scan = now
                if connected and scan_pending and "updating_db" not in fields(client.command("status")):
                    LOG.info("Library synchronized: %d tracks in queue", sync_library(client))
                    scan_pending = False
            except (OSError, ConnectionError, MPDError, ValueError) as exc:
                LOG.error("MPD operation failed: %s", exc)
                client.close()
                connected = False
                scan_pending = False
                next_connect = now + 5
                music = unavailable_music()
            for action in controller.poll():
                if action == "shutdown":
                    try:
                        LOG.info("Shutdown requested")
                        subprocess.run(["sudo", "-n", "/usr/bin/systemctl", "poweroff"], check=True, timeout=10)
                    except (OSError, subprocess.SubprocessError) as exc:
                        LOG.error("Shutdown failed: %s", exc)
                else:
                    player_action = menu.handle(action)
                    if player_action and connected:
                        try:
                            perform(client, player_action)
                        except (OSError, ConnectionError, MPDError, ValueError) as exc:
                            LOG.error("Playback action failed: %s", exc)
                            client.close()
                            connected = False
                            next_connect = now + 5
                            music = unavailable_music()
                    elif player_action:
                        LOG.warning("Cannot perform %s: MPD is unavailable", player_action)
                last_snapshot = 0
            if now - last_snapshot >= 2:
                if connected:
                    try:
                        music = snapshot(client)
                        # Track listens and update companion
                        companion_tracker.update(music)
                        if music.get("state") == "play":
                            companion_state.update_activity()
                            energy = estimate_energy_level(music)
                            # Add energy level to music data for display
                            music["energy_level"] = energy
                            companion_state.mood = "energized" if energy > 0.6 else "calm" if energy < 0.4 else "moderate"
                            if menu.screen != "companion":
                                # Suggest environment based on track
                                suggested_env = companion_state.suggest_environment_for_track(music)
                                if suggested_env != companion_state.current_environment:
                                    companion_state.current_environment = suggested_env
                                    companion_state.database.set_companion_state("current_environment", suggested_env)
                    except (OSError, ConnectionError, MPDError, ValueError) as exc:
                        LOG.error("Cannot read MPD status: %s", exc)
                        client.close()
                        connected = False
                        next_connect = now + 5
                        music = unavailable_music()
                display.draw(menu.frame(music, updates.available(), controller.device is not None, headphones.get()))
                last_snapshot = now
            time.sleep(0.2)
    finally:
        client.close()
        display.close()


if __name__ == "__main__":
    run()
