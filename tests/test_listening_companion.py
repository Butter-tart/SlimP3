"""Tests for the listening companion module."""

import sqlite3
import tempfile
import time
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from listening_companion import (
    CompanionState,
    CompanionTracker,
    ENVIRONMENTS,
    ListenDatabase,
    estimate_energy_level,
)


class TestListenDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.db = ListenDatabase(self.db_path)

    def tearDown(self):
        # Close all connections before cleanup
        import gc
        gc.collect()
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass

    def test_database_creation(self):
        """Test that database schema is created."""
        self.assertTrue(self.db_path.exists())

    def test_log_listen(self):
        """Test logging a listen."""
        self.db.log_listen(
            "test.mp3", "Test Song", "Test Artist", "Test Album", 180, skipped=False
        )
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT * FROM listens WHERE track_path = ?", ("test.mp3",)).fetchone()
            self.assertIsNotNone(row)

    def test_track_stats_update(self):
        """Test that track stats are updated on listen."""
        self.db.log_listen(
            "track.mp3", "Song", "Artist", "Album", 180, skipped=False
        )
        self.db.log_listen(
            "track.mp3", "Song", "Artist", "Album", 200, skipped=False
        )
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT play_count, total_listen_time FROM track_stats WHERE track_path = ?",
                ("track.mp3",),
            ).fetchone()
            self.assertIsNotNone(row)
            self.assertEqual(row[0], 2)  # play_count
            self.assertEqual(row[1], 380)  # total_listen_time

    def test_get_top_tracks(self):
        """Test fetching top tracks."""
        tracks = [
            ("track1.mp3", "Track 1", "Artist A", "Album", 180),
            ("track2.mp3", "Track 2", "Artist B", "Album", 200),
            ("track1.mp3", "Track 1", "Artist A", "Album", 190),
        ]
        for path, title, artist, album, duration in tracks:
            self.db.log_listen(path, title, artist, album, duration, skipped=False)

        top = self.db.get_top_tracks(days=7, limit=10)
        self.assertTrue(any(t["track_path"] == "track1.mp3" for t in top))

    def test_get_top_artists(self):
        """Test fetching top artists."""
        self.db.log_listen("t1.mp3", "S1", "Artist A", "Album", 180, skipped=False)
        self.db.log_listen("t2.mp3", "S2", "Artist A", "Album", 200, skipped=False)
        self.db.log_listen("t3.mp3", "S3", "Artist B", "Album", 150, skipped=False)

        top = self.db.get_top_artists(days=7, limit=10)
        self.assertTrue(len(top) > 0)
        self.assertEqual(top[0]["artist"], "Artist A")

    def test_companion_state_persistence(self):
        """Test storing and retrieving companion state."""
        self.db.set_companion_state("test_key", "test_value")
        value = self.db.get_companion_state("test_key")
        self.assertEqual(value, "test_value")

    def test_companion_state_default(self):
        """Test default value for missing state."""
        value = self.db.get_companion_state("nonexistent", "default")
        self.assertEqual(value, "default")


class TestCompanionState(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.db = ListenDatabase(self.db_path)
        self.state = CompanionState(self.db)

    def tearDown(self):
        import gc
        gc.collect()
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass

    def test_initial_environment(self):
        """Test that companion starts with a valid environment."""
        self.assertIn(self.state.current_environment, ENVIRONMENTS)

    def test_rotate_environment(self):
        """Test rotating through environments."""
        initial = self.state.current_environment
        self.state.rotate_environment()
        self.assertNotEqual(initial, self.state.current_environment)
        self.assertIn(self.state.current_environment, ENVIRONMENTS)

    def test_suggest_environment_chill(self):
        """Test environment suggestion for chill music."""
        music = {
            "title": "Lofi Beat",
            "artist": "Chill Artist",
            "state": "play",
        }
        suggested = self.state.suggest_environment_for_track(music)
        self.assertEqual(suggested, "by_the_lake")

    def test_suggest_environment_night_drive(self):
        """Test environment suggestion for night drive music."""
        music = {
            "title": "Night Drive",
            "artist": "Dark Artist",
            "state": "play",
        }
        suggested = self.state.suggest_environment_for_track(music)
        self.assertEqual(suggested, "night_drive")

    def test_should_enter_companion_mode(self):
        """Test idle detection for companion mode."""
        self.assertFalse(self.state.should_enter_companion_mode(idle_seconds=1))
        time.sleep(1.1)
        self.assertTrue(self.state.should_enter_companion_mode(idle_seconds=1))

    def test_update_activity(self):
        """Test activity updates."""
        time.sleep(0.5)
        self.state.update_activity()
        self.assertFalse(self.state.should_enter_companion_mode(idle_seconds=1))

    def test_get_environment_data(self):
        """Test retrieving environment data."""
        data = self.state.get_environment_data()
        self.assertIn("environment", data)
        self.assertIn("title", data)
        self.assertIn("emoji", data)
        self.assertEqual(data["environment"], self.state.current_environment)

    def test_add_to_session(self):
        """Test adding tracks to session."""
        self.state.add_to_session({"title": "Track 1", "artist": "Artist 1"})
        self.state.add_to_session({"title": "Track 2", "artist": "Artist 2"})
        self.assertEqual(len(self.state.session_listens), 2)


class TestCompanionTracker(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.db = ListenDatabase(self.db_path)
        self.tracker = CompanionTracker(self.db)

    def tearDown(self):
        import gc
        gc.collect()
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass

    def test_track_change_detection(self):
        """Test that tracker detects track changes."""
        music1 = {
            "file": "track1.mp3",
            "title": "Track 1",
            "artist": "Artist 1",
            "state": "play",
        }
        self.tracker.update(music1)
        self.assertEqual(self.tracker.last_track_path, "track1.mp3")

        music2 = {
            "file": "track2.mp3",
            "title": "Track 2",
            "artist": "Artist 2",
            "state": "play",
        }
        time.sleep(0.5)
        self.tracker.update(music2)
        # Verify that a listen was logged for track1
        with sqlite3.connect(self.db_path) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM listens WHERE track_path = ?", ("track1.mp3",)
            ).fetchone()[0]
            self.assertGreater(count, 0)

    def test_pause_handling(self):
        """Test that pausing stops time tracking."""
        music = {
            "file": "track.mp3",
            "title": "Track",
            "artist": "Artist",
            "state": "play",
        }
        self.tracker.update(music)
        self.assertIsNotNone(self.tracker.track_start_time)
        
        music["state"] = "pause"
        self.tracker.update(music)
        self.assertIsNone(self.tracker.track_start_time)


class TestEnergyEstimation(unittest.TestCase):
    def test_high_energy_detection(self):
        """Test detection of high-energy music."""
        music = {"title": "Hard Rock", "artist": "Metal Band"}
        energy = estimate_energy_level(music)
        self.assertGreater(energy, 0.7)

    def test_low_energy_detection(self):
        """Test detection of low-energy music."""
        music = {"title": "Chill Lofi", "artist": "Ambient Artist"}
        energy = estimate_energy_level(music)
        self.assertLess(energy, 0.4)

    def test_default_energy(self):
        """Test default moderate energy."""
        music = {"title": "Unknown", "artist": "Unknown"}
        energy = estimate_energy_level(music)
        self.assertEqual(energy, 0.5)

    def test_all_music_in_range(self):
        """Test that all energy levels are in valid range."""
        test_cases = [
            {"title": "Fast", "artist": "Quick"},
            {"title": "Slow", "artist": "Calm"},
            {"title": "Moderate", "artist": "Normal"},
        ]
        for music in test_cases:
            energy = estimate_energy_level(music)
            self.assertGreaterEqual(energy, 0.0)
            self.assertLessEqual(energy, 1.0)


if __name__ == "__main__":
    unittest.main()

