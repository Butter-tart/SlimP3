"""Linux controller input and Waveshare V4 display."""

import logging
import select
import time

LOG = logging.getLogger(__name__)


class Controller:
    def __init__(self, name):
        import evdev
        self.evdev = evdev
        self.name = name.casefold()
        self.device = None
        self.last_search = 0
        self.axes = {}
        self.keys = set()
        self.shutdown_since = None
        self.shutdown_sent = False

    def find(self):
        if self.device or time.monotonic() - self.last_search < 5:
            return
        self.last_search = time.monotonic()
        for path in self.evdev.list_devices():
            try:
                device = self.evdev.InputDevice(path)
                if self.name in device.name.casefold():
                    self.device = device
                    self.axes.clear()
                    self.keys.clear()
                    LOG.info("Controller connected: %s (%s)", device.name, path)
                    return
                device.close()
            except OSError as exc:
                LOG.warning("Cannot inspect controller %s: %s", path, exc)

    def poll(self):
        self.find()
        if not self.device:
            return []
        e = self.evdev.ecodes
        actions = []
        try:
            if select.select([self.device.fd], [], [], 0)[0]:
                for event in self.device.read():
                    if event.type == e.EV_KEY:
                        if event.value == 1:
                            self.keys.add(event.code)
                            buttons = {
                                e.BTN_SOUTH: "play_pause",
                                e.BTN_TL: "shuffle",
                                e.BTN_TR: "repeat",
                                e.BTN_DPAD_LEFT: "previous",
                                e.BTN_DPAD_RIGHT: "next",
                                e.BTN_DPAD_UP: "volume_up",
                                e.BTN_DPAD_DOWN: "volume_down",
                            }
                            if event.code in buttons:
                                actions.append(buttons[event.code])
                        elif event.value == 0:
                            self.keys.discard(event.code)
                    elif event.type == e.EV_ABS and event.code in (e.ABS_HAT0X, e.ABS_HAT0Y):
                        previous = self.axes.get(event.code, 0)
                        self.axes[event.code] = event.value
                        if event.value and event.value != previous:
                            if event.code == e.ABS_HAT0X:
                                actions.append("previous" if event.value < 0 else "next")
                            else:
                                actions.append("volume_up" if event.value < 0 else "volume_down")
            if e.BTN_START in self.keys and e.BTN_SELECT in self.keys:
                if self.shutdown_since is None:
                    self.shutdown_since = time.monotonic()
                elif not self.shutdown_sent and time.monotonic() - self.shutdown_since >= 3:
                    self.shutdown_sent = True
                    actions.append("shutdown")
            else:
                self.shutdown_since = None
                self.shutdown_sent = False
        except OSError as exc:
            LOG.warning("Controller disconnected: %s", exc)
            self.device.close()
            self.device = None
            self.keys.clear()
            self.shutdown_since = None
            self.shutdown_sent = False
        return actions


class Display:
    def __init__(self):
        from PIL import Image, ImageDraw, ImageFont
        from waveshare_epd import epd2in13_V4
        self.Image, self.ImageDraw = Image, ImageDraw
        self.epd = epd2in13_V4.EPD()
        self.font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
        self.bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        self.epd.init()
        self.last = None

    def draw(self, data):
        if data == self.last:
            return
        image = self.Image.new("1", (self.epd.height, self.epd.width), 255)
        draw = self.ImageDraw.Draw(image)

        def fit(text, font, width):
            text = str(text).replace("\n", " ")
            if draw.textbbox((0, 0), text, font=font)[2] <= width:
                return text
            while text and draw.textbbox((0, 0), text + "...", font=font)[2] > width:
                text = text[:-1]
            return text + "..."

        draw.rectangle((0, 0, 249, 21), fill=0)
        draw.text((6, 2), "SlimP3", font=self.font, fill=255)
        if data.get("update_available"):
            draw.text((80, 2), "UPDATE", font=self.font, fill=255)
        draw.text((150, 2), data["state"].upper(), font=self.font, fill=255)
        draw.text((6, 29), fit(data["title"], self.bold, 238), font=self.bold, fill=0)
        draw.text((6, 52), fit(data["artist"], self.font, 238), font=self.font, fill=0)
        draw.text((6, 70), fit(data["album"], self.font, 238), font=self.font, fill=0)
        volume = data["volume"] if data["volume"] != "-1" else "--"
        flags = ("SHUF " if data["shuffle"] else "") + ("REPEAT" if data["repeat"] else "")
        draw.line((0, 95, 249, 95), fill=0)
        draw.text((6, 100), "VOL " + volume + "   " + flags, font=self.font, fill=0)
        self.epd.display(self.epd.getbuffer(image))
        self.last = data.copy()

    def close(self):
        self.epd.sleep()


class ConsoleDisplay:
    def __init__(self):
        self.last = None

    def draw(self, data):
        if data != self.last:
            LOG.info("Now playing: %s", data)
            self.last = data.copy()

    def close(self):
        pass
