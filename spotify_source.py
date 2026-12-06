"""Spotify integration for SlimP3 - lightweight streaming support."""

import json
import logging
import os
from pathlib import Path

LOG = logging.getLogger(__name__)

# Try importing spotipy, provide graceful fallback
try:
    import spotipy
    from spotipy.oauth2 import SpotifyClientCredentials
    SPOTIPY_AVAILABLE = True
except ImportError:
    SPOTIPY_AVAILABLE = False
    LOG.warning("spotipy not installed - Spotify support disabled")


class SpotifyError(Exception):
    """Raised when Spotify operation fails."""
    pass


class SpotifyAuth:
    """Handle Spotify authentication."""
    
    def __init__(self, creds_file=None):
        """
        Initialize Spotify authentication.
        
        Args:
            creds_file: Path to credentials JSON file
                       If None, uses environment variables
        """
        if not SPOTIPY_AVAILABLE:
            raise SpotifyError("spotipy not installed")
        
        self.creds_file = creds_file or Path.home() / ".config" / "slimp3" / "spotify_creds.json"
        self.client_id = None
        self.client_secret = None
        self.client = None
        self._load_credentials()
    
    def _load_credentials(self):
        """Load credentials from file or environment."""
        # Try environment variables first
        self.client_id = os.environ.get("SPOTIFY_CLIENT_ID")
        self.client_secret = os.environ.get("SPOTIFY_CLIENT_SECRET")
        
        # Try credentials file
        if not self.client_id and self.creds_file.exists():
            try:
                with open(self.creds_file) as f:
                    creds = json.load(f)
                    self.client_id = creds.get("client_id")
                    self.client_secret = creds.get("client_secret")
                    LOG.info("Loaded Spotify credentials from file")
            except (json.JSONDecodeError, IOError) as e:
                LOG.warning("Failed to load Spotify credentials file: %s", e)
        
        if not self.client_id or not self.client_secret:
            raise SpotifyError(
                "Spotify credentials not configured. "
                "Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET env vars "
                "or create ~/.config/slimp3/spotify_creds.json"
            )
    
    def save_credentials(self, client_id, client_secret):
        """Save credentials to file."""
        self.creds_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.creds_file, "w") as f:
            json.dump({
                "client_id": client_id,
                "client_secret": client_secret,
            }, f)
        self.client_id = client_id
        self.client_secret = client_secret
        LOG.info("Saved Spotify credentials")
    
    def connect(self):
        """Establish Spotify connection."""
        try:
            auth_manager = SpotifyClientCredentials(
                client_id=self.client_id,
                client_secret=self.client_secret
            )
            self.client = spotipy.Spotify(auth_manager=auth_manager)
            # Test connection
            self.client.current_user_saved_tracks(limit=1)
            LOG.info("Connected to Spotify")
            return True
        except Exception as e:
            LOG.error("Failed to connect to Spotify: %s", e)
            raise SpotifyError("Spotify connection failed: {}".format(e))
    
    def is_connected(self):
        """Check if connected to Spotify."""
        return self.client is not None


class SpotifyPlayer:
    """Spotify playback controller."""
    
    def __init__(self, auth=None):
        """
        Initialize Spotify player.
        
        Args:
            auth: SpotifyAuth instance
        """
        if not SPOTIPY_AVAILABLE:
            raise SpotifyError("spotipy not installed")
        
        self.auth = auth
        self.current_track = None
        self.search_results = []
        self.queue = []
        self.queue_index = 0
    
    def search(self, query, search_type="track", limit=10):
        """
        Search Spotify library.
        
        Args:
            query: Search string
            search_type: "track", "artist", or "playlist"
            limit: Maximum results to return
        
        Returns:
            list: Search results with track info
        """
        if not self.auth or not self.auth.is_connected():
            raise SpotifyError("Not connected to Spotify")
        
        try:
            results = self.auth.client.search(
                q=query,
                type=search_type,
                limit=limit
            )
            
            tracks = []
            if search_type == "track" and "tracks" in results:
                items = results["tracks"].get("items", [])
                for track in items:
                    tracks.append({
                        "id": track["id"],
                        "title": track["name"],
                        "artist": ", ".join([a["name"] for a in track["artists"]]),
                        "album": track["album"]["name"],
                        "uri": track["uri"],
                        "duration_ms": track["duration_ms"],
                        "preview_url": track.get("preview_url"),
                    })
            
            self.search_results = tracks
            LOG.info("Search found %d tracks", len(tracks))
            return tracks
        
        except Exception as e:
            LOG.error("Search failed: %s", e)
            raise SpotifyError("Search failed: {}".format(e))
    
    def add_to_queue(self, track_id):
        """Add track to playback queue."""
        track = next((t for t in self.search_results if t["id"] == track_id), None)
        if track:
            self.queue.append(track)
            LOG.info("Added to queue: %s", track["title"])
            return track
        raise SpotifyError("Track not found")
    
    def get_track_info(self, track_id):
        """Get detailed track information."""
        if not self.auth or not self.auth.is_connected():
            raise SpotifyError("Not connected to Spotify")
        
        try:
            track = self.auth.client.track(track_id)
            return {
                "id": track["id"],
                "title": track["name"],
                "artist": ", ".join([a["name"] for a in track["artists"]]),
                "album": track["album"]["name"],
                "uri": track["uri"],
                "duration_ms": track["duration_ms"],
                "popularity": track["popularity"],
                "explicit": track["explicit"],
            }
        except Exception as e:
            LOG.error("Failed to get track info: %s", e)
            raise SpotifyError("Could not get track info")
    
    def clear_queue(self):
        """Clear playback queue."""
        self.queue = []
        self.queue_index = 0


class SpotifySource:
    """Spotify as music source."""
    
    def __init__(self):
        """Initialize Spotify source."""
        self.auth = None
        self.player = None
        self.enabled = False
        self._init_spotify()
    
    def _init_spotify(self):
        """Try to initialize Spotify support."""
        try:
            if not SPOTIPY_AVAILABLE:
                LOG.info("Spotify support disabled (spotipy not installed)")
                return
            
            self.auth = SpotifyAuth()
            self.auth.connect()
            self.player = SpotifyPlayer(self.auth)
            self.enabled = True
            LOG.info("Spotify source initialized")
        except SpotifyError as e:
            LOG.warning("Spotify not available: %s", e)
            self.enabled = False
        except Exception as e:
            LOG.warning("Unexpected error initializing Spotify: %s", e)
            self.enabled = False
    
    def is_available(self):
        """Check if Spotify is available."""
        return self.enabled
    
    def search_tracks(self, query, limit=10):
        """Search for tracks on Spotify."""
        if not self.enabled:
            return []
        
        try:
            return self.player.search(query, "track", limit)
        except SpotifyError as e:
            LOG.error("Spotify search failed: %s", e)
            return []
    
    def get_track_uri(self, track_id):
        """Get Spotify URI for a track (for playback)."""
        # Find in search results or fetch
        track = next((t for t in self.player.search_results if t["id"] == track_id), None)
        if track:
            return track["uri"]
        
        # Try fetching directly
        try:
            track_info = self.player.get_track_info(track_id)
            return track_info["uri"]
        except SpotifyError:
            return None


__all__ = [
    "SpotifyAuth",
    "SpotifyPlayer",
    "SpotifySource",
    "SpotifyError",
    "SPOTIPY_AVAILABLE",
]
