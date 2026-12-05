"""Controller-driven built-in apps for the e-paper display."""

from datetime import datetime
import logging
from pathlib import Path
import shutil
import time

LOG = logging.getLogger(__name__)
APPS = ("Music", "Audiobook", "Clock", "System Status", "Bluetooth Status", "Settings")
SETTINGS = ("Shuffle", "Repeat", "Volume -", "Volume +")


class Menu:
    def __init__(self, audiobook_player=None):
        self.screen = "music"
        self.selected = 0
        self.setting = 0
        self.system = ("Loading...",)
        self.last_system_check = 0
        self.audiobook_player = audiobook_player
        self.audiobook_selected = 0
        self.audiobook_screen = "library"

    def handle(self, action):
        if action == "menu":
            self.screen = "menu"
            return None
        if action == "back":
            if self.screen == "menu":
                self.screen = "music"
            elif self.screen == "audiobook":
                if self.audiobook_screen == "playing":
                    self.audiobook_screen = "library"
                else:
                    self.screen = "menu"
            elif self.screen != "music":
                self.screen = "menu"
            return None
        if self.screen == "music":
            return action
        if self.screen == "menu":
            if action in ("volume_up", "volume_down"):
                delta = -1 if action == "volume_up" else 1
                self.selected = (self.selected + delta) % len(APPS)
            elif action == "play_pause":
                self.screen = ("music", "audiobook", "clock", "system", "bluetooth", "settings")[self.selected]
                if self.screen == "audiobook":
                    self.audiobook_screen = "library"
            return None
        if self.screen == "audiobook":
            if self.audiobook_screen == "library":
                if action in ("volume_up", "volume_down"):
                    delta = -1 if action == "volume_up" else 1
                    books = self.audiobook_player.library.audiobooks
                    self.audiobook_selected = (self.audiobook_selected + delta) % len(books) if books else 0
                elif action == "play_pause":
                    if self.audiobook_player.library.audiobooks:
                        if self.audiobook_player.select_audiobook(self.audiobook_selected):
                            self.audiobook_screen = "playing"
            elif self.audiobook_screen == "playing":
                if action == "play_pause":
                    return "play_pause"
                elif action == "next":
                    return "next"
                elif action == "previous":
                    return "previous"
                elif action == "volume_up":
                    return "volume_up"
                elif action == "volume_down":
                    return "volume_down"
            return None
        if self.screen == "settings":
            if action in ("volume_up", "volume_down"):
                delta = -1 if action == "volume_up" else 1
                self.setting = (self.setting + delta) % len(SETTINGS)
            elif action == "play_pause":
                return ("shuffle", "repeat", "volume_down", "volume_up")[self.setting]
        return None

    def frame(self, music, update_available, controller_connected, headphones):
        if self.screen == "music":
            return {**music, "screen": "music", "update_available": update_available}
        if self.screen == "menu":
            return {"screen": "list", "title": "Apps", "items": APPS, "selected": self.selected}
        if self.screen == "audiobook":
            if self.audiobook_screen == "library":
                audiobooks = self.audiobook_player.library.audiobooks
                if not audiobooks:
                    return {"screen": "info", "title": "Audiobook", "lines": (
                        "No audiobooks found",
                        "",
                        "Place audio files in",
                        "~/Music/Audiobooks"
                    )}
                book_titles = [book["title"] for book in audiobooks]
                return {"screen": "list", "title": "Library", "items": book_titles, "selected": self.audiobook_selected}
            else:
                audiobook = self.audiobook_player.get_current_audiobook()
                if audiobook:
                    duration_str = self.audiobook_player.format_duration(audiobook["duration"])
                    return {
                        "screen": "audiobook",
                        "title": audiobook["title"],
                        "author": audiobook["author"],
                        "duration": duration_str,
                        "state": music.get("state", "stop").upper(),
                    }
                return {"screen": "info", "title": "Audiobook", "lines": ("Error loading audiobook",)}
        if self.screen == "clock":
            now = datetime.now().astimezone()
            return {"screen": "info", "title": "Clock",
                    "lines": (now.strftime("%H:%M"), now.strftime("%a %d %b %Y"), now.strftime("%Z"))}
        if self.screen == "system":
            now = time.monotonic()
            if not self.last_system_check or now - self.last_system_check >= 30:
                self.system = system_info()
                self.last_system_check = now
            return {"screen": "info", "title": "System Status", "lines": self.system}
        if self.screen == "bluetooth":
            return {"screen": "info", "title": "Bluetooth Status", "lines": (
                "Controller: " + ("Connected" if controller_connected else "Disconnected"),
                "Headphones: " + headphones,
            )}
        settings = (
            "Shuffle: " + ("On" if music.get("shuffle") else "Off") if music.get("state") != "unavailable" else "Shuffle: unavailable",
            "Repeat: " + ("On" if music.get("repeat") else "Off") if music.get("state") != "unavailable" else "Repeat: unavailable",
            "Volume -", "Volume +",
        )
        return {"screen": "list", "title": "Settings", "items": settings, "selected": self.setting}


def system_info():
    lines = []
    try:
        uptime = int(float(Path("/proc/uptime").read_text().split()[0]) // 60)
        lines.append(f"Uptime: {uptime // 60}h {uptime % 60:02d}m")
    except (OSError, ValueError, IndexError) as exc:
        LOG.warning("Cannot read uptime: %s", exc)
        lines.append("Uptime: unavailable")
    try:
        temperature = int(Path("/sys/class/thermal/thermal_zone0/temp").read_text()) / 1000
        lines.append(f"CPU: {temperature:.0f} C")
    except (OSError, ValueError) as exc:
        LOG.warning("Cannot read CPU temperature: %s", exc)
        lines.append("CPU: unavailable")
    try:
        free = shutil.disk_usage(Path.home()).free / (1024 ** 3)
        lines.append(f"Storage free: {free:.1f} GiB")
    except OSError as exc:
        LOG.warning("Cannot read storage: %s", exc)
        lines.append("Storage: unavailable")
    return tuple(lines)
