import unittest
from unittest.mock import Mock, patch

from slimp3.menu import Menu


class MenuTests(unittest.TestCase):
    def setUp(self):
        self.menu = Menu()
        self.music = {"state": "play", "title": "Song", "artist": "Artist",
                      "album": "Album", "volume": "50", "shuffle": False, "repeat": True}

    def test_navigation_keeps_music_playing_and_returns_to_player(self):
        audiobook_player = Mock()
        audiobook_player.library.audiobooks = []
        menu = Menu(audiobook_player)
        self.assertIsNone(menu.handle("menu"))
        # At Music (0), go down once to Library (1)
        self.assertIsNone(menu.handle("volume_down"))
        self.assertEqual(menu.selected, 1)
        # Open Library
        self.assertIsNone(menu.handle("play_pause"))
        self.assertEqual(menu.screen, "library")
        # Back to menu
        self.assertIsNone(menu.handle("back"))
        self.assertEqual(menu.screen, "menu")
        # Go down once more to Audiobook (2)
        menu.handle("volume_down")
        self.assertEqual(menu.selected, 2)
        menu.handle("play_pause")
        self.assertEqual(menu.screen, "audiobook")
        self.assertIsNone(menu.handle("back"))
        # Back to menu, selected is still 2
        self.assertEqual(menu.screen, "menu")
        # Go down twice more to Clock (4)
        menu.handle("volume_down")
        menu.handle("volume_down")
        self.assertEqual(menu.selected, 4)
        menu.handle("play_pause")
        self.assertEqual(menu.screen, "clock")
        self.assertEqual(menu.frame(self.music, False, True, "Connected")["title"], "Clock")

    def test_back_from_app_menu_returns_to_music(self):
        self.menu.handle("menu")
        self.menu.handle("back")
        self.assertEqual(self.menu.screen, "music")

    def test_menu_wraps_and_settings_forward_player_actions(self):
        audiobook_player = Mock()
        audiobook_player.library.audiobooks = []
        menu = Menu(audiobook_player)
        menu.handle("menu")
        menu.handle("volume_up")
        # We're at index 0 (Music), going up wraps to index 8 (Settings)
        self.assertEqual(menu.selected, 8)
        menu.handle("play_pause")
        self.assertEqual(menu.screen, "settings")
        self.assertEqual(menu.handle("play_pause"), "shuffle")
        menu.handle("volume_down")
        self.assertEqual(menu.handle("play_pause"), "repeat")
        menu.handle("volume_down")
        self.assertEqual(menu.handle("play_pause"), "volume_down")
        frame = menu.frame(self.music, False, False, "Not configured")
        self.assertEqual(frame["items"][:2], ("Shuffle: Off", "Repeat: On"))
        self.music["state"] = "unavailable"
        self.assertEqual(menu.frame(self.music, False, False, "Not configured")["items"][0],
                         "Shuffle: unavailable")

    def test_bluetooth_screen_reflects_cached_connection_status(self):
        self.menu.screen = "bluetooth"
        frame = self.menu.frame(self.music, False, True, "Disconnected")
        self.assertEqual(frame["lines"], ("Controller: Connected", "Headphones: Disconnected"))

    def test_system_data_is_cached_for_30_seconds(self):
        self.menu.screen = "system"
        with patch("slimp3.menu.system_info", return_value=("Uptime: 1h",)) as info:
            with patch("slimp3.menu.time.monotonic", side_effect=[100, 110, 130]):
                for _ in range(3):
                    self.menu.frame(self.music, False, False, "Not configured")
        self.assertEqual(info.call_count, 2)

    def test_apps_remain_usable_when_mpd_cannot_connect(self):
        # Test that menu navigation works even when MPD is unavailable
        audiobook_player = Mock()
        audiobook_player.library.audiobooks = []
        menu = Menu(audiobook_player)
        music_unavailable = {"state": "unavailable", "title": "MPD unavailable", "artist": "",
                             "album": "", "volume": "-1", "shuffle": False, "repeat": False}
        
        # Verify we can open menu
        menu.handle("menu")
        self.assertEqual(menu.screen, "menu")
        
        # Navigate to Library (1 down from Music)
        menu.handle("volume_down")
        menu.handle("play_pause")
        self.assertEqual(menu.screen, "library")
        
        # Back to menu and navigate to Clock 
        # At Library(1), need 3 more downs to reach Clock(4): 1→2→3→4
        menu.handle("back")
        for _ in range(3):
            menu.handle("volume_down")
        self.assertEqual(menu.selected, 4)
        menu.handle("play_pause")
        self.assertEqual(menu.screen, "clock")
        
        # Verify frame renders without crashing when MPD is unavailable
        frame = menu.frame(music_unavailable, False, False, "Not configured")
        self.assertEqual(frame["title"], "Clock")


if __name__ == "__main__":
    unittest.main()
