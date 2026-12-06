"""Controller-driven built-in apps for the e-paper display."""

from datetime import datetime
import logging
from pathlib import Path
import shutil
import time

from .listening_companion import CompanionState, estimate_energy_level
from .companion_character import (
    get_character_pose,
    get_character_description,
    render_character_screen,
    render_mini_character,
)
from .stats_widget import get_listening_stats_widget, render_stats_mini
from .song_library import SongLibrary

LOG = logging.getLogger(__name__)
APPS = ("Music", "Library", "Audiobook", "Companion", "Clock", "System Status", "Bluetooth Status", "Updates", "Settings")
SETTINGS = ("Shuffle", "Repeat", "Volume -", "Volume +")


class Menu:
    def __init__(self, audiobook_player=None, companion_state=None, auto_updater=None, song_library=None):
        self.screen = "music"
        self.selected = 0
        self.setting = 0
        self.system = ("Loading...",)
        self.last_system_check = 0
        self.audiobook_player = audiobook_player
        self.audiobook_selected = 0
        self.audiobook_screen = "library"
        self.companion_state = companion_state
        self.companion_screen = "overview"
        self.companion_selected = 0
        self.last_music_snapshot = None
        self.idle_timer = 0
        self.auto_updater = auto_updater
        self.update_screen = "menu"  # menu, checking, available, installing, done, error
        self.song_library = song_library
        self.library_selected = 0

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
            elif self.screen == "companion":
                self.screen = "menu"
            elif self.screen != "music":
                self.screen = "menu"
            return None
        if self.screen == "music":
            if self.companion_state:
                self.idle_timer += 0.2  # Accumulate time
                if self.idle_timer >= 300:  # 5 minutes idle
                    if self.companion_state.should_enter_companion_mode(idle_seconds=0):
                        self.screen = "companion"
                        self.companion_state.update_activity()
                        self.idle_timer = 0
            return action
        if self.screen == "menu":
            if action in ("volume_up", "volume_down"):
                delta = -1 if action == "volume_up" else 1
                self.selected = (self.selected + delta) % len(APPS)
            elif action == "play_pause":
                # Map selected index to screen
                screen_map = {
                    0: "music",
                    1: "library",
                    2: "audiobook",
                    3: "companion",
                    4: "clock",
                    5: "system",
                    6: "bluetooth",
                    7: "updates",
                    8: "settings"
                }
                self.screen = screen_map.get(self.selected, "music")
                if self.screen == "audiobook":
                    self.audiobook_screen = "library"
                elif self.screen == "companion":
                    self.companion_screen = "overview"
                elif self.screen == "updates":
                    self.update_screen = "menu"
                elif self.screen == "library":
                    self.library_selected = 0
                    if self.song_library:
                        self.song_library.refresh()
            return None
        if self.screen == "library":
            if action in ("volume_up", "volume_down"):
                delta = -1 if action == "volume_up" else 1
                songs = self.song_library.songs if self.song_library else []
                self.library_selected = (self.library_selected + delta) % len(songs) if songs else 0
            elif action == "play_pause":
                if self.song_library and self.song_library.songs:
                    song = self.song_library.songs[self.library_selected]
                    return ("play_song", song["file"])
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
        if self.screen == "companion":
            if self.companion_state:
                self.companion_state.update_activity()
                if action in ("volume_up", "volume_down"):
                    delta = -1 if action == "volume_up" else 1
                    screens = ["overview", "top_tracks", "top_artists", "environment"]
                    self.companion_selected = (self.companion_selected + delta) % len(screens)
                    self.companion_screen = screens[self.companion_selected]
                elif action == "next":
                    self.companion_state.rotate_environment()
                elif action == "previous":
                    # Rotate backwards
                    env_keys = list(self.companion_state.database.get_companion_state("environments", "{}") or {})
                    if env_keys:
                        env_keys.reverse()
                        self.companion_state.rotate_environment()
            return None
        if self.screen == "updates":
            if self.update_screen == "menu" and action == "play_pause":
                        # Trigger update installation
                        if self.auto_updater and self.auto_updater.available():
                            self.update_screen = "installing"
                            # Install in background thread
                            def install_bg():
                                try:
                                    from .auto_updater import install_update
                                    status = install_update(restart_service=True)
                                    self.update_screen = "done" if status["success"] else "error"
                                except Exception as e:
                                    LOG.error("Install error: %s", e)
                                    self.update_screen = "error"
                    
                            import threading
                            t = threading.Thread(target=install_bg, daemon=True)
                            t.start()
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
            # Add VIBE character to music screen
            frame = {**music, "screen": "music", "update_available": update_available}
            if self.companion_state:
                energy = music.get("energy_level", 0.5)
                current_env = self.companion_state.current_environment
                frame["vibe_character"] = render_mini_character(energy)
                frame["vibe_description"] = get_character_description(energy, current_env)
                
                # Add listening stats widget
                stats = get_listening_stats_widget(self.companion_state)
                if stats:
                    frame["stats_widget"] = stats
                    frame["stats_line"] = render_stats_mini(stats)
            return frame
        if self.screen == "menu":
            return {"screen": "list", "title": "Apps", "items": APPS, "selected": self.selected}
        if self.screen == "library":
            if not self.song_library or not self.song_library.songs:
                return {"screen": "info", "title": "Library", "lines": (
                    "No songs found",
                    "",
                    "Add songs to",
                    "~/Music/SlimP3"
                )}
            song_titles = [self.song_library.get_display_title(s) for s in self.song_library.songs]
            return {"screen": "list", "title": "Library", "items": song_titles, "selected": self.library_selected}
        if self.screen == "companion":
            if not self.companion_state:
                return {"screen": "info", "title": "Companion", "lines": ("Companion unavailable",)}
            
            env_data = self.companion_state.get_environment_data()
            top_tracks = self.companion_state.database.get_top_tracks(days=7, limit=5)
            top_artists = self.companion_state.database.get_top_artists(days=7, limit=5)
            energy = env_data.get("energy_level", 0.5)
            current_env = self.companion_state.current_environment
            
            if self.companion_screen == "overview":
                # Show VIBE character with stats
                pose_lines = get_character_pose(energy, current_env)
                lines = tuple(pose_lines) + (
                    f"Songs today: {env_data['session_songs']}",
                    f"Mood: {env_data['mood']}",
                    f"Streak: {env_data['listening_streak']} days",
                )
                return {"screen": "info", "title": "Meet VIBE", "lines": lines}
            elif self.companion_screen == "top_tracks":
                if not top_tracks:
                    return {"screen": "info", "title": "Top Tracks", "lines": ("No data yet",)}
                track_names = [f"{t['artist'][:10]} - {t['title'][:15]}" for t in top_tracks[:3]]
                return {"screen": "list", "title": "Top Tracks", "items": track_names, "selected": 0}
            elif self.companion_screen == "top_artists":
                if not top_artists:
                    return {"screen": "info", "title": "Top Artists", "lines": ("No data yet",)}
                artist_names = [f"{a['artist'][:20]}" for a in top_artists[:3]]
                return {"screen": "list", "title": "Top Artists", "items": artist_names, "selected": 0}
            elif self.companion_screen == "environment":
                lines = (
                    env_data['emoji'],
                    env_data['title'],
                    env_data['description'],
                    "Press LEFT/RIGHT to rotate",
                )
                return {"screen": "info", "title": "Environment", "lines": lines}
            
            return {"screen": "info", "title": "Companion", "lines": ("Unknown screen",)}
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
        if self.screen == "updates":
            if not self.auto_updater:
                return {"screen": "info", "title": "Updates", "lines": ("Updates unavailable",)}
            
            if self.update_screen == "menu":
                status = self.auto_updater.get_status()
                if status["update_available"]:
                    lines = (
                        "[UPDATE AVAILABLE]",
                        "",
                        "Press PLAY to install",
                        "Press BACK to cancel",
                    )
                else:
                    lines = (
                        "No updates available",
                        "",
                        "Last check: just now",
                        "Press BACK to menu",
                    )
                return {"screen": "info", "title": "Updates", "lines": lines}
            elif self.update_screen == "installing":
                return {"screen": "info", "title": "Installing Update", "lines": (
                    "Installing...",
                    "",
                    "Please wait",
                    "Music continues playing",
                )}
            elif self.update_screen == "done":
                return {"screen": "info", "title": "Update Complete", "lines": (
                    "Update installed!",
                    "",
                    "Service restarting...",
                    "Press any key to continue",
                )}
            elif self.update_screen == "error":
                status = self.auto_updater.get_status()
                msg = status.get("last_status", {}).get("message", "Unknown error")
                return {"screen": "info", "title": "Update Failed", "lines": (
                    msg[:20],
                    "",
                    "Press BACK to retry",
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
