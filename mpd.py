"""Small, synchronous client for the local MPD text protocol."""

import socket


class MPDError(Exception):
    pass


class MPDClient:
    def __init__(self, host="127.0.0.1", port=16600):
        self.host = host
        self.port = port
        self.socket = None
        self.reader = None

    def connect(self):
        self.close()
        self.socket = socket.create_connection((self.host, self.port), timeout=5)
        self.reader = self.socket.makefile("r", encoding="utf-8", newline="\n")
        greeting = self.reader.readline()
        if not greeting.startswith("OK MPD "):
            self.close()
            raise MPDError("Invalid MPD greeting: " + greeting.strip())

    def close(self):
        if self.reader is not None:
            self.reader.close()
            self.reader = None
        if self.socket is not None:
            self.socket.close()
            self.socket = None

    def command(self, name, *args):
        if self.socket is None or self.reader is None:
            raise MPDError("Not connected to MPD")
        def quote(value):
            value = str(value)
            if "\n" in value or "\r" in value:
                raise ValueError("MPD arguments cannot contain newlines")
            return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'

        message = " ".join([name] + [quote(arg) for arg in args]) + "\n"
        self.socket.sendall(message.encode("utf-8"))
        result = []
        while True:
            line = self.reader.readline()
            if not line:
                raise ConnectionError("MPD disconnected")
            line = line.rstrip("\r\n")
            if line == "OK":
                return result
            if line.startswith("ACK "):
                raise MPDError(line)
            key, separator, value = line.partition(": ")
            if not separator:
                raise MPDError("Invalid MPD response: " + line)
            result.append((key.lower(), value))


def fields(lines):
    return dict(lines)


def files(lines):
    return [value for key, value in lines if key == "file"]
