"""Song library browser for SlimP3."""

import logging

LOG = logging.getLogger(__name__)


class SongLibrary:
    """Manages song library discovery and display."""

    def __init__(self, mpd_client):
        self.mpd_client = mpd_client
        self.songs = []
        self.refresh()

    def refresh(self):
        """Retrieve all songs from MPD and sort alphabetically."""
        self.songs = []
        try:
            # Get all files from MPD's database
            response = self.mpd_client.command("listallinfo")
            
            # Parse the response to get file entries
            current_file = None
            current_data = {}
            
            for line in response:
                if line.startswith("file:"):
                    if current_file is not None:
                        self.songs.append(current_data)
                    current_file = line[5:].strip()
                    current_data = {
                        "file": current_file,
                        "title": current_file.rsplit("/", 1)[-1],  # Fallback to filename
                        "artist": "Unknown Artist",
                        "album": "",
                    }
                elif line.startswith("Title:"):
                    current_data["title"] = line[6:].strip()
                elif line.startswith("Artist:"):
                    current_data["artist"] = line[7:].strip()
                elif line.startswith("Album:"):
                    current_data["album"] = line[6:].strip()
            
            # Add the last song
            if current_file is not None:
                self.songs.append(current_data)
            
            # Sort alphabetically by title
            self.songs.sort(key=lambda s: s["title"].lower())
            
            LOG.info("Song library loaded: %d songs", len(self.songs))
        except Exception as exc:
            LOG.warning("Failed to load song library: %s", exc)
            self.songs = []

    def get_song(self, index):
        """Get a song by index."""
        if 0 <= index < len(self.songs):
            return self.songs[index]
        return None

    def get_display_title(self, song):
        """Get a display-friendly title for a song."""
        if not song:
            return ""
        return f"{song['title']} - {song['artist']}"
