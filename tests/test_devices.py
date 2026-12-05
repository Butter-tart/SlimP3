import types
import unittest
from unittest.mock import Mock, patch

from slimp3.devices import Controller, Display


class ControllerTests(unittest.TestCase):
    def setUp(self):
        codes = types.SimpleNamespace(
            EV_KEY=1, EV_ABS=3, BTN_SOUTH=304, BTN_EAST=305, BTN_TL=310, BTN_TR=311,
            BTN_SELECT=314, BTN_START=315, BTN_DPAD_UP=544,
            BTN_DPAD_DOWN=545, BTN_DPAD_LEFT=546, BTN_DPAD_RIGHT=547,
            ABS_X=0, ABS_Y=1, ABS_HAT0X=16, ABS_HAT0Y=17,
        )
        self.controller = Controller.__new__(Controller)
        self.controller.evdev = types.SimpleNamespace(ecodes=codes)
        self.controller.name = "8bitdo"
        self.controller.last_search = 0
        self.controller.axes = {}
        self.controller.axis_ranges = {}
        self.controller.keys = set()
        self.controller.shutdown_since = None
        self.controller.shutdown_sent = False
        self.controller.select_chord = False
        self.device = types.SimpleNamespace(fd=1, read=lambda: [])
        self.controller.device = self.device

    def event(self, event_type, code, value):
        return types.SimpleNamespace(type=event_type, code=code, value=value)

    def poll_events(self, events):
        self.device.read = lambda: events
        with patch("slimp3.devices.select.select", return_value=([1], [], [])):
            return self.controller.poll()

    def test_hat_and_buttons_ignore_repeats(self):
        e = self.controller.evdev.ecodes
        events = [
            self.event(e.EV_ABS, e.ABS_HAT0X, 1),
            self.event(e.EV_ABS, e.ABS_HAT0X, 1),
            self.event(e.EV_KEY, e.BTN_SOUTH, 1),
            self.event(e.EV_KEY, e.BTN_SOUTH, 2),
            self.event(e.EV_ABS, e.ABS_HAT0Y, -1),
        ]
        self.assertEqual(self.poll_events(events), ["next", "play_pause", "volume_up"])

    def test_shutdown_requires_both_buttons_held_and_only_fires_once(self):
        e = self.controller.evdev.ecodes
        with patch("slimp3.devices.time.monotonic") as clock:
            clock.return_value = 10
            self.assertEqual(self.poll_events([
                self.event(e.EV_KEY, e.BTN_START, 1),
                self.event(e.EV_KEY, e.BTN_SELECT, 1),
            ]), [])
            clock.return_value = 12.9
            self.assertEqual(self.poll_events([]), [])
            clock.return_value = 13
            self.assertEqual(self.poll_events([]), ["shutdown"])
            clock.return_value = 14
            self.assertEqual(self.poll_events([]), [])
            self.assertEqual(self.poll_events([self.event(e.EV_KEY, e.BTN_START, 0)]), [])
            clock.return_value = 15
            self.assertEqual(self.poll_events([self.event(e.EV_KEY, e.BTN_START, 1)]), [])
            clock.return_value = 18
            self.assertEqual(self.poll_events([]), ["shutdown"])

    def test_select_release_opens_menu_but_shutdown_chord_does_not(self):
        e = self.controller.evdev.ecodes
        self.assertEqual(self.poll_events([
            self.event(e.EV_KEY, e.BTN_SELECT, 1),
            self.event(e.EV_KEY, e.BTN_SELECT, 0),
        ]), ["menu"])
        self.assertEqual(self.poll_events([
            self.event(e.EV_KEY, e.BTN_SELECT, 1),
            self.event(e.EV_KEY, e.BTN_START, 1),
            self.event(e.EV_KEY, e.BTN_START, 0),
            self.event(e.EV_KEY, e.BTN_SELECT, 0),
        ]), [])

    def test_analog_dpad_threshold_and_neutral(self):
        e = self.controller.evdev.ecodes
        self.device.absinfo = lambda code: types.SimpleNamespace(min=0, max=255)
        self.assertEqual(self.poll_events([self.event(e.EV_ABS, e.ABS_X, 255)]), ["next"])
        self.assertEqual(self.poll_events([self.event(e.EV_ABS, e.ABS_X, 250)]), [])
        self.assertEqual(self.poll_events([self.event(e.EV_ABS, e.ABS_X, 127)]), [])
        self.assertEqual(self.poll_events([self.event(e.EV_ABS, e.ABS_X, 0)]), ["previous"])


class DisplayTests(unittest.TestCase):
    def test_menu_displays_selected_item_and_does_not_refresh_unchanged_frame(self):
        display = Display.__new__(Display)
        display.Image = Mock()
        display.ImageDraw = Mock()
        draw = display.ImageDraw.Draw.return_value
        draw.textbbox.return_value = (0, 0, 20, 10)
        display.epd = Mock(height=250, width=122)
        display.font = Mock()
        display.bold = Mock()
        display.last = None
        frame = {"screen": "list", "title": "Apps",
                 "items": ("Music", "Clock", "System Status", "Bluetooth Status", "Settings"),
                 "selected": 4}
        display.draw(frame)
        self.assertIn("> Settings", [call.args[1] for call in draw.text.call_args_list])
        display.draw(frame)
        self.assertEqual(display.epd.display.call_count, 1)

    def test_update_indicator_appears_and_clears(self):
        display = Display.__new__(Display)
        display.Image = Mock()
        display.ImageDraw = Mock()
        draw = display.ImageDraw.Draw.return_value
        draw.textbbox.return_value = (0, 0, 20, 10)
        display.epd = Mock(height=250, width=122)
        display.font = Mock()
        display.bold = Mock()
        display.last = None
        data = {
            "state": "play", "title": "Song", "artist": "Artist", "album": "Album",
            "volume": "25", "shuffle": False, "repeat": False, "update_available": True,
        }
        display.draw(data)
        self.assertIn("UPDATE", [call.args[1] for call in draw.text.call_args_list])
        draw.text.reset_mock()
        data["update_available"] = False
        display.draw(data)
        self.assertNotIn("UPDATE", [call.args[1] for call in draw.text.call_args_list])


if __name__ == "__main__":
    unittest.main()
