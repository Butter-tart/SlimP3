"""Spotify music browsing app for menu."""

import logging

LOG = logging.getLogger(__name__)


class SpotifyApp:
    """Browse and play Spotify music."""
    
    def __init__(self, spotify_source):
        """
        Initialize Spotify app.
        
        Args:
            spotify_source: SpotifySource instance
        """
        self.spotify = spotify_source
        self.screen = "disabled" if not spotify_source.is_available() else "menu"
        self.search_query = ""
        self.search_results = []
        self.selected_index = 0
        self.error_message = None
    
    def handle_action(self, action):
        """
        Handle controller input.
        
        Args:
            action: Action string from controller
        """
        if self.screen == "disabled":
            return None
        
        if self.screen == "menu":
            if action == "volume_up":
                # Scroll search results up
                self.selected_index = max(0, self.selected_index - 1)
            elif action == "volume_down":
                # Scroll search results down
                if self.search_results:
                    self.selected_index = min(
                        len(self.search_results) - 1,
                        self.selected_index + 1
                    )
            elif action == "play_pause":
                # Play selected track
                if self.search_results and self.selected_index < len(self.search_results):
                    self.play_selected_track()
        
        elif self.screen == "search":
            # Handle search input (future: on-device keyboard)
            pass
        
        return None
    
    def play_selected_track(self):
        """Play currently selected track."""
        if not self.search_results or self.selected_index >= len(self.search_results):
            self.error_message = "No track selected"
            return False
        
        track = self.search_results[self.selected_index]
        LOG.info("Playing: %s - %s", track["artist"], track["title"])
        self.error_message = None
        return True
    
    def search_spotify(self, query):
        """Search for music on Spotify."""
        if not query:
            self.error_message = "Empty query"
            return False
        
        try:
            self.search_query = query
            self.search_results = self.spotify.search_tracks(query, limit=20)
            self.selected_index = 0
            LOG.info("Search results: %d tracks", len(self.search_results))
            self.error_message = None
            return True
        except Exception as e:
            self.error_message = "Search failed: {}".format(str(e)[:30])
            LOG.error("Spotify search error: %s", e)
            return False
    
    def get_track_display(self, index):
        """Get display text for a track."""
        if index >= len(self.search_results):
            return ""
        
        track = self.search_results[index]
        # Truncate for display
        title = track["title"][:25]
        artist = track["artist"][:20]
        return "{} - {}".format(artist, title)
    
    def render_menu_screen(self):
        """Render Spotify menu screen."""
        if not self.spotify.is_available():
            return {
                "screen": "info",
                "title": "Spotify",
                "lines": ("Spotify not configured",),
            }
        
        if not self.search_results:
            return {
                "screen": "info",
                "title": "Spotify Search",
                "lines": (
                    "No results yet",
                    "",
                    "Search for music:",
                    "Use device or WiFi app",
                ),
            }
        
        # Show search results as list
        track_names = [self.get_track_display(i) for i in range(len(self.search_results))]
        
        return {
            "screen": "list",
            "title": "Spotify Results",
            "items": track_names,
            "selected": self.selected_index,
        }
    
    def render_now_playing(self):
        """Render now playing screen."""
        return {
            "screen": "info",
            "title": "Now Playing (Spotify)",
            "lines": (
                "Track info would appear here",
                "Integration with MPD needed",
                "For full playback support",
            ),
        }


__all__ = ["SpotifyApp"]
