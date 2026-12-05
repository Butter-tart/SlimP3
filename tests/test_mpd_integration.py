import socket
import threading
import unittest

from slimp3.mpd import MPDClient, MPDError


class MPDProtocolTests(unittest.TestCase):
    def test_protocol_over_tcp_and_error_response(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        server.settimeout(3)
        received = []

        def serve():
            conn, _ = server.accept()
            with conn, conn.makefile("rb") as stream:
                conn.sendall(b"OK MPD 0.23.0\n")
                received.append(stream.readline())
                conn.sendall(b"state: play\nvolume: 25\nOK\n")
                received.append(stream.readline())
                conn.sendall(b"ACK [5@0] {bad} unknown command\n")

        thread = threading.Thread(target=serve)
        thread.start()
        client = MPDClient(port=server.getsockname()[1])
        try:
            client.connect()
            self.assertEqual(client.command("status"), [("state", "play"), ("volume", "25")])
            with self.assertRaises(MPDError):
                client.command("bad")
            self.assertEqual(received, [b"status\n", b"bad\n"])
        finally:
            client.close()
            thread.join(timeout=3)
            server.close()
        self.assertFalse(thread.is_alive())


if __name__ == "__main__":
    unittest.main()
