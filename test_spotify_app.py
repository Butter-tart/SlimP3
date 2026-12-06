"""Tests for Spotify app."""

import unittest
from unittest.mock import MagicMock, patch

from spotify_app import SpotifyApp


class TestSpotifyApp(unittest.TestCase):
    """Test Spotify app functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_spotify = MagicMock()
        self.app = SpotifyApp(self.mock_spotify)
    
    def test_init_disabled_when_unavailable(self):
        """Test app is disabled if Spotify not available."""
        self.mock_spotify.is_available.return_value = False
        app = SpotifyApp(self.mock_spotify)
        self.assertEqual(app.screen, "disabled")
    
    def test_init_menu_when_available(self):
        """Test app shows menu when Spotify is available."""
        self.mock_spotify.is_available.return_value = True
        app = SpotifyApp(self.mock_spotify)
        self.assertEqual(app.screen, "menu")
    
    def test_volume_up_scrolls_up(self):
        """Test volume_up scrolls search results up."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = [
            {"title": "Song 1", "artist": "Artist 1"},
            {"title": "Song 2", "artist": "Artist 2"},
            {"title": "Song 3", "artist": "Artist 3"},
        ]
        self.app.selected_index = 2
        self.app.handle_action("volume_up")
        self.assertEqual(self.app.selected_index, 1)
    
    def test_volume_down_scrolls_down(self):
        """Test volume_down scrolls search results down."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = [
            {"title": "Song 1", "artist": "Artist 1"},
            {"title": "Song 2", "artist": "Artist 2"},
            {"title": "Song 3", "artist": "Artist 3"},
        ]
        self.app.selected_index = 0
        self.app.handle_action("volume_down")
        self.assertEqual(self.app.selected_index, 1)
    
    def test_volume_up_stops_at_zero(self):
        """Test volume_up doesn't scroll past top."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = [
            {"title": "Song 1", "artist": "Artist 1"},
        ]
        self.app.selected_index = 0
        self.app.handle_action("volume_up")
        self.assertEqual(self.app.selected_index, 0)
    
    def test_volume_down_stops_at_end(self):
        """Test volume_down doesn't scroll past end."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = [
            {"title": "Song 1", "artist": "Artist 1"},
        ]
        self.app.selected_index = 0
        self.app.handle_action("volume_down")
        self.assertEqual(self.app.selected_index, 0)
    
    def test_search_spotify(self):
        """Test searching for tracks on Spotify."""
        self.mock_spotify.is_available.return_value = True
        self.mock_spotify.search_tracks.return_value = [
            {"title": "Track 1", "artist": "Artist A"},
            {"title": "Track 2", "artist": "Artist B"},
        ]
        
        result = self.app.search_spotify("test query")
        
        self.assertTrue(result)
        self.mock_spotify.search_tracks.assert_called_once_with("test query", limit=20)
        self.assertEqual(len(self.app.search_results), 2)
        self.assertEqual(self.app.selected_index, 0)
    
    def test_search_empty_query(self):
        """Test search with empty query fails."""
        self.mock_spotify.is_available.return_value = True
        result = self.app.search_spotify("")
        
        self.assertFalse(result)
        self.assertIsNotNone(self.app.error_message)
    
    def test_search_error_handling(self):
        """Test search error is caught and reported."""
        self.mock_spotify.is_available.return_value = True
        self.mock_spotify.search_tracks.side_effect = Exception("Network error")
        
        result = self.app.search_spotify("query")
        
        self.assertFalse(result)
        self.assertIn("Search failed", self.app.error_message)
    
    def test_play_selected_track(self):
        """Test playing a selected track."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = [
            {"title": "Song 1", "artist": "Artist 1"},
        ]
        self.app.selected_index = 0
        
        result = self.app.play_selected_track()
        
        self.assertTrue(result)
        self.assertIsNone(self.app.error_message)
    
    def test_play_no_track_selected(self):
        """Test play fails with no track selected."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = []
        
        result = self.app.play_selected_track()
        
        self.assertFalse(result)
        self.assertIsNotNone(self.app.error_message)
    
    def test_get_track_display(self):
        """Test track display formatting."""
        self.app.search_results = [
            {"title": "Very Long Song Title Here", "artist": "Very Long Artist Name Here"},
        ]
        
        display = self.app.get_track_display(0)
        
        self.assertIn("Very Long Artist Nam", display)
        self.assertLess(len(display), 60)
    
    def test_render_menu_screen_unavailable(self):
        """Test render when Spotify not configured."""
        self.mock_spotify.is_available.return_value = False
        
        frame = self.app.render_menu_screen()
        
        self.assertEqual(frame["screen"], "info")
        self.assertIn("Spotify not configured", str(frame["lines"]))
    
    def test_render_menu_screen_no_results(self):
        """Test render with no search results."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = []
        
        frame = self.app.render_menu_screen()
        
        self.assertEqual(frame["screen"], "info")
        self.assertIn("No results yet", str(frame["lines"]))
    
    def test_render_menu_screen_with_results(self):
        """Test render with search results."""
        self.mock_spotify.is_available.return_value = True
        self.app.search_results = [
            {"title": "Song 1", "artist": "Artist 1"},
            {"title": "Song 2", "artist": "Artist 2"},
        ]
        self.app.selected_index = 0
        
        frame = self.app.render_menu_screen()
        
        self.assertEqual(frame["screen"], "list")
        self.assertEqual(len(frame["items"]), 2)
        self.assertEqual(frame["selected"], 0)
    
    def test_render_now_playing_screen(self):
        """Test render now playing screen."""
        frame = self.app.render_now_playing()
        
        self.assertEqual(frame["screen"], "info")
        self.assertIn("Now Playing", frame["title"])


if __name__ == "__main__":
    unittest.main()
