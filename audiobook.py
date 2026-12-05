"""Audiobook player app for SlimP3."""

import json
import logging
from pathlib import Path
import subprocess

LOG = logging.getLogger(__name__)

SUPPORTED_FORMATS = (".m4b", ".m4a", ".mp3", ".flac", ".ogg", ".wav")


class AudiobookLibrary:
    """Manages audiobook discovery and metadata."""

    def __init__(self, library_dir=None):
        if library_dir is None:
            library_dir = Path.home() / "Music" / "Audiobooks"
        self.library_dir = Path(library_dir)
        self.library_dir.mkdir(parents=True, exist_ok=True)
        self.state_dir = Path.home() / ".config" / "slimp3" / "audiobook"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.audiobooks = []
        self.refresh()

    def refresh(self):
        """Scan for audiobook files and cache metadata."""
        self.audiobooks = []
        if not self.library_dir.exists():
            return

        for audiobook_file in self.library_dir.glob("**/*"):
            if audiobook_file.is_file() and audiobook_file.suffix.lower() in SUPPORTED_FORMATS:
                try:
                    metadata = self._extract_metadata(audiobook_file)
                    self.audiobooks.append({
                        "path": str(audiobook_file),
                        "title": metadata.get("title", audiobook_file.stem),
                        "author": metadata.get("author", "Unknown Author"),
                        "duration": metadata.get("duration", 0),
                        "file": audiobook_file.name,
                    })
                except Exception as exc:
                    LOG.warning("Failed to load audiobook %s: %s", audiobook_file.name, exc)

    def _extract_metadata(self, audiobook_path):
        """Extract metadata (title, author, duration) from audiobook file."""
        metadata = {
            "title": Path(audiobook_path).stem,
            "author": "Unknown Author",
            "duration": 0,
        }

        try:
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format_tags,format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1:noprint_wrappers=1", str(audiobook_path)],
                capture_output=True, text=True, timeout=5
            )

            lines = result.stdout.strip().split("\n")
            if lines and lines[0]:
                try:
                    metadata["duration"] = int(float(lines[0]))
                except (ValueError, IndexError):
                    pass

            # Try to extract title and artist with ffprobe
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format_tags=title,artist",
                 "-of", "default=noprint_wrappers=1", str(audiobook_path)],
                capture_output=True, text=True, timeout=5
            )

            for line in result.stdout.strip().split("\n"):
                if line.startswith("TAG:title="):
                    metadata["title"] = line[len("TAG:title="):].strip()
                elif line.startswith("TAG:artist="):
                    metadata["author"] = line[len("TAG:artist="):].strip()

        except (OSError, subprocess.TimeoutExpired) as exc:
            LOG.debug("Could not extract metadata from %s: %s", audiobook_path, exc)

        return metadata

    def get_audiobook(self, index):
        """Get an audiobook by index."""
        if 0 <= index < len(self.audiobooks):
            return self.audiobooks[index]
        return None


class AudiobookPlayer:
    """Manages playback state for audiobooks via MPD."""

    def __init__(self, library, mpd_client=None):
        self.library = library
        self.mpd_client = mpd_client
        self.current_audiobook_index = None
        self.load_state()

    def load_state(self):
        """Load last played audiobook from state file."""
        state_file = self.library.state_dir / "playback_state.json"
        try:
            if state_file.exists():
                with open(state_file) as f:
                    state = json.load(f)
                    self.current_audiobook_index = state.get("book_index")
        except Exception as exc:
            LOG.warning("Could not load audiobook state: %s", exc)

    def save_state(self):
        """Save current audiobook selection."""
        state_file = self.library.state_dir / "playback_state.json"
        try:
            with open(state_file, "w") as f:
                json.dump({
                    "book_index": self.current_audiobook_index,
                }, f)
        except Exception as exc:
            LOG.warning("Could not save audiobook state: %s", exc)

    def select_audiobook(self, index):
        """Select an audiobook to play."""
        audiobook = self.library.get_audiobook(index)
        if audiobook and self.mpd_client:
            try:
                self.current_audiobook_index = index
                self.mpd_client.command("clear")
                self.mpd_client.command("add", audiobook["path"])
                self.mpd_client.command("play")
                self.save_state()
                LOG.info("Playing audiobook: %s", audiobook["title"])
                return True
            except Exception as exc:
                LOG.error("Failed to play audiobook: %s", exc)
                return False
        return False

    def get_current_audiobook(self):
        """Get the currently playing audiobook."""
        return self.library.get_audiobook(self.current_audiobook_index) if self.current_audiobook_index is not None else None

    def format_duration(self, seconds):
        """Format duration in seconds to HH:MM:SS."""
        if seconds < 0:
            return "00:00:00"
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
