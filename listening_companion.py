"""Music listening companion: tracks listens, manages environments, and creates dynamic reactions."""

import json
import logging
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path

LOG = logging.getLogger(__name__)

ENVIRONMENTS = {
    "record_shop": {
        "title": "Record Shop",
        "emoji": "🎵",
        "description": "Dusty vinyl collection",
        "moods": ["discovering", "browsing", "focused"],
    },
    "downtown": {
        "title": "Downtown",
        "emoji": "🏙️",
        "description": "City streets and energy",
        "moods": ["energized", "moving", "vibrant"],
    },
    "by_the_lake": {
        "title": "By the Lake",
        "emoji": "🌊",
        "description": "Peaceful waterside",
        "moods": ["calm", "reflective", "serene"],
    },
    "night_drive": {
        "title": "Night Drive",
        "emoji": "🌙",
        "description": "Late night cruising",
        "moods": ["introspective", "dreamy", "contemplative"],
    },
    "studio": {
        "title": "Studio",
        "emoji": "🎧",
        "description": "In the music creation space",
        "moods": ["creative", "focused", "inspired"],
    },
}

ENERGY_LEVELS = {
    "low": 0.0,
    "chill": 0.3,
    "moderate": 0.5,
    "energetic": 0.7,
    "intense": 1.0,
}


class ListenDatabase:
    """SQLite database for tracking listens and statistics."""

    def __init__(self, db_path=None):
        if db_path is None:
            db_path = Path.home() / ".config/slimp3/listens.db"
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _init_schema(self):
        """Create tables if they don't exist."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS listens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    track_path TEXT NOT NULL,
                    title TEXT,
                    artist TEXT,
                    album TEXT,
                    listened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    duration_seconds INTEGER,
                    skip BOOLEAN DEFAULT 0
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS track_stats (
                    track_path TEXT PRIMARY KEY,
                    title TEXT,
                    artist TEXT,
                    album TEXT,
                    play_count INTEGER DEFAULT 0,
                    skip_count INTEGER DEFAULT 0,
                    total_listen_time INTEGER DEFAULT 0,
                    last_played TIMESTAMP,
                    favorite BOOLEAN DEFAULT 0
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS daily_stats (
                    date TEXT PRIMARY KEY,
                    track_count INTEGER DEFAULT 0,
                    total_time INTEGER DEFAULT 0,
                    environments TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS companion_state (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)
            conn.commit()

    def log_listen(self, track_path, title, artist, album, duration, skipped=False):
        """Record a listen event."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    """INSERT INTO listens 
                    (track_path, title, artist, album, duration_seconds, skip)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (track_path, title, artist, album, duration, skipped)
                )
                # Update track stats
                skip_count = 1 if skipped else 0
                listen_time = 0 if skipped else duration
                conn.execute(
                    """INSERT INTO track_stats 
                    (track_path, title, artist, album, play_count, skip_count, total_listen_time, last_played)
                    VALUES (?, ?, ?, ?, 1, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(track_path) DO UPDATE SET
                    play_count = play_count + 1,
                    skip_count = skip_count + ?,
                    total_listen_time = total_listen_time + ?,
                    last_played = CURRENT_TIMESTAMP""",
                    (track_path, title, artist, album, skip_count, listen_time, skip_count, listen_time)
                )
                conn.commit()
        except sqlite3.Error as exc:
            LOG.error("Failed to log listen: %s", exc)

    def get_top_tracks(self, days=7, limit=10):
        """Get top played tracks from the last N days."""
        since = datetime.now() - timedelta(days=days)
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    """SELECT track_path, title, artist, play_count, total_listen_time
                    FROM track_stats
                    WHERE last_played > ?
                    ORDER BY play_count DESC
                    LIMIT ?""",
                    (since.isoformat(), limit)
                ).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as exc:
            LOG.error("Failed to fetch top tracks: %s", exc)
            return []

    def get_top_artists(self, days=7, limit=10):
        """Get top artists from the last N days."""
        since = datetime.now() - timedelta(days=days)
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    """SELECT artist, COUNT(*) as play_count, SUM(total_listen_time) as total_time
                    FROM track_stats
                    WHERE last_played > ?
                    GROUP BY artist
                    ORDER BY play_count DESC
                    LIMIT ?""",
                    (since.isoformat(), limit)
                ).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as exc:
            LOG.error("Failed to fetch top artists: %s", exc)
            return []

    def get_daily_stats(self, date=None):
        """Get stats for a specific day."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute(
                    """SELECT * FROM daily_stats WHERE date = ?""",
                    (date,)
                ).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as exc:
            LOG.error("Failed to fetch daily stats: %s", exc)
            return None

    def set_companion_state(self, key, value):
        """Store companion state persistently."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    """INSERT INTO companion_state (key, value) VALUES (?, ?)
                    ON CONFLICT(key) DO UPDATE SET value = ?""",
                    (key, value, value)
                )
                conn.commit()
        except sqlite3.Error as exc:
            LOG.error("Failed to set companion state: %s", exc)

    def get_companion_state(self, key, default=None):
        """Retrieve companion state."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                row = conn.execute(
                    """SELECT value FROM companion_state WHERE key = ?""",
                    (key,)
                ).fetchone()
                return row[0] if row else default
        except sqlite3.Error as exc:
            LOG.error("Failed to get companion state: %s", exc)
            return default


class CompanionState:
    """Manages the listening companion's state and environment."""

    def __init__(self, database):
        self.database = database
        self.current_environment = "record_shop"
        self.session_start = time.monotonic()
        self.last_activity = time.monotonic()
        self.mood = "discovering"
        self.session_listens = []
        self.listening_streak = 0
        self.personality_traits = {}
        self._load_state()

    def _load_state(self):
        """Load companion state from database."""
        saved_env = self.database.get_companion_state("current_environment", "record_shop")
        self.current_environment = saved_env if saved_env in ENVIRONMENTS else "record_shop"

    def update_activity(self):
        """Record user activity to prevent idle transitions."""
        self.last_activity = time.monotonic()

    def should_enter_companion_mode(self, idle_seconds=300):
        """Check if should automatically enter companion mode (5 minutes idle)."""
        return time.monotonic() - self.last_activity >= idle_seconds

    def suggest_environment_for_track(self, music_data):
        """Suggest an environment based on track energy/mood."""
        # Simple heuristic: check if artist/title has keywords
        title = (music_data.get("title", "") + music_data.get("artist", "")).lower()

        if any(word in title for word in ["chill", "lofi", "ambient", "sleep"]):
            return "by_the_lake"
        elif any(word in title for word in ["drive", "night", "dark", "dream"]):
            return "night_drive"
        elif any(word in title for word in ["studio", "remix", "producer", "beat"]):
            return "studio"
        elif any(word in title for word in ["city", "urban", "street", "metro"]):
            return "downtown"

        return "record_shop"

    def rotate_environment(self):
        """Rotate to a different environment."""
        env_keys = list(ENVIRONMENTS.keys())
        current_idx = env_keys.index(self.current_environment)
        next_idx = (current_idx + 1) % len(env_keys)
        self.current_environment = env_keys[next_idx]
        self.database.set_companion_state("current_environment", self.current_environment)
        return self.current_environment

    def add_to_session(self, track_data):
        """Add a track to the current listening session."""
        self.session_listens.append({
            "title": track_data.get("title"),
            "artist": track_data.get("artist"),
            "timestamp": datetime.now().isoformat()
        })

    def get_reaction_message(self, music_data, energy_level):
        """Generate a personalized reaction message based on the track."""
        artist = music_data.get("artist", "Unknown")
        title = music_data.get("title", "Untitled")

        reactions = [
            f"Enjoying '{title}' by {artist}",
            f"🎧 {artist} - nice choice!",
            f"Vibing to '{title}'",
            f"Love this energy from {artist}",
            f"💿 {title} is a gem",
            f"Great taste - {artist}!",
            f"✨ {title} hits different",
            f"This {artist} track slaps",
        ]

        import random
        return random.choice(reactions)

    def get_environment_data(self):
        """Return comprehensive environment and state data."""
        env_info = ENVIRONMENTS[self.current_environment].copy()
        return {
            "environment": self.current_environment,
            "title": env_info["title"],
            "emoji": env_info["emoji"],
            "description": env_info["description"],
            "mood": self.mood,
            "session_songs": len(self.session_listens),
            "listening_streak": self.listening_streak,
        }


class CompanionTracker:
    """Tracks track changes and auto-logs listens."""

    def __init__(self, database):
        self.database = database
        self.last_track_path = None
        self.track_start_time = None
        self.min_listen_time = 10  # Minimum seconds to count as a listen

    def update(self, music_data):
        """Update tracker with current music state."""
        current_path = music_data.get("file", "")
        current_state = music_data.get("state", "stop")

        # Track changed
        if current_path != self.last_track_path:
            if self.last_track_path and self.track_start_time:
                # Log the previous track if minimum listen time met
                elapsed = time.monotonic() - self.track_start_time
                if elapsed >= self.min_listen_time:
                    self.database.log_listen(
                        self.last_track_path,
                        music_data.get("title"),
                        music_data.get("artist"),
                        music_data.get("album"),
                        int(elapsed),
                        skipped=(elapsed < 30)  # Mark as skipped if < 30s
                    )
                    LOG.info("Logged listen: %s by %s", music_data.get("title"), music_data.get("artist"))

            self.last_track_path = current_path
            self.track_start_time = time.monotonic() if current_state == "play" else None
        elif current_state == "play" and not self.track_start_time:
            self.track_start_time = time.monotonic()
        elif current_state != "play":
            self.track_start_time = None


def estimate_energy_level(music_data):
    """Estimate energy level (0.0 to 1.0) based on available metadata."""
    # Simple heuristic based on title/artist
    text = (music_data.get("title", "") + music_data.get("artist", "")).lower()

    if any(word in text for word in ["fast", "intense", "hard", "punk", "metal", "rock"]):
        return 0.9
    elif any(word in text for word in ["energetic", "pop", "dance", "funk", "upbeat"]):
        return 0.7
    elif any(word in text for word in ["indie", "alternative", "pop"]):
        return 0.5
    elif any(word in text for word in ["chill", "lofi", "ambient", "sleep", "relax"]):
        return 0.2

    return 0.5  # Default moderate


__all__ = [
    "ListenDatabase",
    "CompanionState",
    "CompanionTracker",
    "ENVIRONMENTS",
    "estimate_energy_level",
]
