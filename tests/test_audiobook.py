"""Tests for the audiobook player module."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from slimp3.audiobook import AudiobookLibrary, AudiobookPlayer


class TestAudiobookLibrary(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.library_dir = Path(self.temp_dir.name)
        self.library = AudiobookLibrary(self.library_dir)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_library_creation(self):
        """Test that library directory is created."""
        self.assertTrue(self.library.library_dir.exists())

    def test_refresh_empty_library(self):
        """Test refresh with no audiobooks."""
        self.library.refresh()
        self.assertEqual(len(self.library.audiobooks), 0)

    def test_get_audiobook_by_index(self):
        """Test retrieving a non-existent audiobook."""
        result = self.library.get_audiobook(0)
        self.assertIsNone(result)

    @patch("slimp3.audiobook.subprocess.run")
    def test_extract_metadata_with_ffprobe(self, mock_run):
        """Test metadata extraction using ffprobe."""
        mock_run.side_effect = [
            MagicMock(stdout="3600\n", returncode=0),
            MagicMock(stdout="TAG:title=Test Book\nTAG:artist=Author Name\n", returncode=0),
        ]
        
        test_file = self.library_dir / "test.m4b"
        test_file.touch()
        
        metadata = self.library._extract_metadata(test_file)
        self.assertEqual(metadata["title"], "Test Book")
        self.assertEqual(metadata["author"], "Author Name")
        self.assertEqual(metadata["duration"], 3600)

    def test_extract_metadata_fallback(self):
        """Test metadata extraction with fallback to filename."""
        test_file = self.library_dir / "My Audiobook.m4b"
        test_file.touch()
        
        # With subprocess.run raising an exception, should use filename
        metadata = self.library._extract_metadata(test_file)
        self.assertEqual(metadata["title"], "My Audiobook")
        self.assertEqual(metadata["author"], "Unknown Author")


class TestAudiobookPlayer(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.library_dir = Path(self.temp_dir.name)
        self.library = AudiobookLibrary(self.library_dir)
        self.mock_client = MagicMock()
        self.player = AudiobookPlayer(self.library, self.mock_client)
        # Clear any saved state
        self.player.current_audiobook_index = None

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_player_initialization(self):
        """Test player initialization."""
        self.assertIsNone(self.player.current_audiobook_index)

    def test_save_state(self):
        """Test saving playback state."""
        self.player.current_audiobook_index = 2
        self.player.save_state()
        
        state_file = self.player.library.state_dir / "playback_state.json"
        self.assertTrue(state_file.exists())
        
        with open(state_file) as f:
            data = json.load(f)
        self.assertEqual(data["book_index"], 2)

    def test_load_state(self):
        """Test loading playback state."""
        state_file = self.player.library.state_dir / "playback_state.json"
        with open(state_file, "w") as f:
            json.dump({"book_index": 1}, f)
        
        new_player = AudiobookPlayer(self.library, self.mock_client)
        self.assertEqual(new_player.current_audiobook_index, 1)

    def test_format_duration(self):
        """Test duration formatting."""
        self.assertEqual(self.player.format_duration(0), "00:00:00")
        self.assertEqual(self.player.format_duration(3661), "01:01:01")
        self.assertEqual(self.player.format_duration(7322), "02:02:02")
        self.assertEqual(self.player.format_duration(-1), "00:00:00")

    def test_get_current_audiobook_none(self):
        """Test getting current audiobook when none selected."""
        result = self.player.get_current_audiobook()
        self.assertIsNone(result)

    def test_select_audiobook_no_books(self):
        """Test selecting audiobook with empty library."""
        result = self.player.select_audiobook(0)
        self.assertFalse(result)
        self.mock_client.command.assert_not_called()


if __name__ == "__main__":
    unittest.main()
