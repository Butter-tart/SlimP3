import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from slimp3.mpd import MPDClient, fields, files
from slimp3.player import initialize_volume, perform, snapshot, sync_library


class FakeMPD:
    def __init__(self, library=(), queue=(), status=None, song=None):
        self.library = list(library)
        self.queue = list(queue)
        self.status = status or {"state": "stop", "volume": "50", "random": "0", "repeat": "0"}
        self.song = song or {}
        self.commands = []

    def command(self, name, *args):
        self.commands.append((name, *args))
        if name == "listallinfo":
            return [("file", path) for path in self.library]
        if name == "playlistinfo":
            return [("file", path) for path in self.queue]
        if name == "status":
            return list(self.status.items())
        if name == "currentsong":
            return list(self.song.items())
        if name == "add":
            self.queue.append(args[0])
        return []


class PlayerTests(unittest.TestCase):
    def test_initial_volume_is_set_only_once(self):
        client = FakeMPD()
        with TemporaryDirectory() as directory:
            marker = Path(directory) / "state" / "initialized"
            initialize_volume(client, marker)
            initialize_volume(client, marker)
            self.assertTrue(marker.exists())
            self.assertEqual(client.commands.count(("setvol", 25)), 1)

    def test_new_library_starts_once_without_duplicate_files(self):
        client = FakeMPD(["one.mp3", "one.mp3", "folder/two.mp3"])
        self.assertEqual(sync_library(client), 2)
        self.assertEqual(client.queue, ["one.mp3", "folder/two.mp3"])
        self.assertEqual(client.commands.count(("play",)), 1)
        sync_library(client)
        self.assertEqual(client.commands.count(("play",)), 1)

    def test_refresh_preserves_existing_queue_and_playback(self):
        client = FakeMPD(["old.mp3", "new.mp3"], ["old.mp3"], {"state": "pause"})
        sync_library(client)
        self.assertEqual(client.queue, ["old.mp3", "new.mp3"])
        self.assertNotIn(("play",), client.commands)
        self.assertNotIn(("clear",), client.commands)

    def test_play_pause_and_volume_limits(self):
        client = FakeMPD(status={"state": "play", "volume": "98"})
        perform(client, "play_pause")
        perform(client, "volume_up")
        self.assertIn(("pause", 1), client.commands)
        self.assertIn(("setvol", 100), client.commands)
        client.status = {"state": "pause", "volume": "2"}
        perform(client, "play_pause")
        perform(client, "volume_down")
        self.assertIn(("pause", 0), client.commands)
        self.assertIn(("setvol", 0), client.commands)

    def test_modes_and_unavailable_volume(self):
        client = FakeMPD(status={"random": "1", "repeat": "0", "volume": "-1"})
        perform(client, "shuffle")
        perform(client, "repeat")
        self.assertIn(("random", 0), client.commands)
        self.assertIn(("repeat", 1), client.commands)
        with self.assertRaises(ValueError):
            perform(client, "volume_up")

    def test_snapshot_uses_filename_for_untagged_music(self):
        client = FakeMPD(song={"file": "album/song.mp3"})
        self.assertEqual(snapshot(client)["title"], "song.mp3")
        self.assertEqual(snapshot(client)["artist"], "Unknown artist")

    def test_protocol_parsing_preserves_repeated_files(self):
        lines = [("file", "a.mp3"), ("title", "A"), ("file", "b.mp3")]
        self.assertEqual(files(lines), ["a.mp3", "b.mp3"])
        self.assertEqual(fields([("state", "play")]), {"state": "play"})

    def test_protocol_quotes_and_rejects_line_injection(self):
        class FakeSocket:
            def __init__(self):
                self.data = b""

            def sendall(self, data):
                self.data += data

        from io import StringIO
        client = MPDClient()
        client.socket = FakeSocket()
        client.reader = StringIO("OK\n")
        client.command("add", 'a "quote"\\song.mp3')
        self.assertEqual(client.socket.data, b'add "a \\"quote\\"\\\\song.mp3"\n')
        with self.assertRaises(ValueError):
            client.command("add", "bad\nclear")


if __name__ == "__main__":
    unittest.main()
