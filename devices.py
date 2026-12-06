"""Linux controller input and Waveshare V4 display."""

import logging
import select
import time

LOG = logging.getLogger(__name__)
MENU_PARTIAL_REFRESH_LIMIT = 10
MUSIC_PARTIAL_REFRESH_LIMIT = 20


class Controller:
    def __init__(self, name):
        import evdev
        self.evdev = evdev
        self.name = name.casefold()
        self.device = None
        self.last_search = 0
        self.axes = {}
        self.axis_ranges = {}
        self.keys = set()
        self.shutdown_since = None
        self.shutdown_sent = False
        self.select_chord = False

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
                    self.axis_ranges.clear()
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
                            if e.BTN_START in self.keys and e.BTN_SELECT in self.keys:
                                self.select_chord = True
                            buttons = {
                                e.BTN_SOUTH: "play_pause",
                                e.BTN_EAST: "back",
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
                            if event.code == e.BTN_SELECT and event.code in self.keys:
                                if not self.select_chord:
                                    actions.append("menu")
                                self.select_chord = False
                            self.keys.discard(event.code)
                    elif event.type == e.EV_ABS and event.code in (e.ABS_HAT0X, e.ABS_HAT0Y, e.ABS_X, e.ABS_Y):
                        value = event.value
                        if event.code in (e.ABS_X, e.ABS_Y):
                            if event.code not in self.axis_ranges:
                                info = self.device.absinfo(event.code)
                                self.axis_ranges[event.code] = (info.min, info.max)
                            minimum, maximum = self.axis_ranges[event.code]
                            center = (minimum + maximum) / 2
                            threshold = (maximum - minimum) * 0.3
                            value = -1 if event.value < center - threshold else 1 if event.value > center + threshold else 0
                        previous = self.axes.get(event.code, 0)
                        self.axes[event.code] = value
                        if value and value != previous:
                            if event.code in (e.ABS_HAT0X, e.ABS_X):
                                action = "previous" if value < 0 else "next"
                            else:
                                action = "volume_up" if value < 0 else "volume_down"
                            if action not in actions:
                                actions.append(action)
            if e.BTN_START in self.keys and e.BTN_SELECT in self.keys:
                if self.shutdown_since is None:
                    self.shutdown_since = time.monotonic()
                elif not self.shutdown_sent and time.monotonic() - self.shutdown_since >= 3:
                    self.shutdown_sent = True
                    actions.append("shutdown")
            else:
                self.shutdown_since = None
                self.shutdown_sent = False
                self.select_chord = False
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
        self.initialize()
        self.last = None
        self.partial_ready = False
        self.partial_refreshes = 0
        self.last_volume = None

    def initialize(self):
        if self.epd.init() != 0:
            raise RuntimeError("Waveshare V4 display initialization failed")

    def show(self, image, is_menu, is_music=False):
        buffer = self.epd.getbuffer(image)
        if is_menu:
            if self.partial_ready and self.partial_refreshes < MENU_PARTIAL_REFRESH_LIMIT:
                self.epd.displayPartial(buffer)
                self.partial_refreshes += 1
            else:
                if self.partial_ready:
                    self.initialize()
                self.epd.displayPartBaseImage(buffer)
                self.partial_ready = True
                self.partial_refreshes = 0
        elif is_music:
            if self.partial_ready and self.partial_refreshes < MUSIC_PARTIAL_REFRESH_LIMIT:
                self.epd.displayPartial(buffer)
                self.partial_refreshes += 1
            else:
                if self.partial_ready:
                    self.initialize()
                self.epd.displayPartBaseImage(buffer)
                self.partial_ready = True
                self.partial_refreshes = 0
        else:
            if self.partial_ready:
                self.initialize()
            self.epd.display(buffer)
            self.partial_ready = False
            self.partial_refreshes = 0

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
        is_music_screen = data.get("screen", "music") == "music"
        
        if not is_music_screen:
            draw.text((6, 2), fit(data["title"], self.font, 238), font=self.font, fill=255)
            if data["screen"] == "list":
                selected = data["selected"]
                start = (selected // 4) * 4
                for index, item in enumerate(data["items"][start:start + 4], start):
                    prefix = "> " if index == selected else "  "
                    draw.text((6, 26 + (index - start) * 18), fit(prefix + item, self.font, 238),
                              font=self.font, fill=0)
                draw.text((6, 103), "Up/Down  A: select  B: back", font=self.font, fill=0)
            elif data["screen"] == "audiobook":
                draw.text((6, 29), fit(data["author"], self.font, 238), font=self.font, fill=0)
                draw.line((0, 45, 249, 45), fill=0)
                draw.text((6, 50), fit(data["state"], self.font, 238), font=self.font, fill=0)
                draw.text((6, 70), fit("Duration: " + data["duration"], self.font, 238), font=self.font, fill=0)
                draw.text((6, 103), "A: play/pause  ◄►: skip  ▲▼: volume  B: back", font=self.font, fill=0)
            else:
                for index, line in enumerate(data["lines"][:3]):
                    draw.text((6, 30 + index * 21), fit(line, self.font, 238), font=self.font, fill=0)
                draw.text((6, 103), "B: apps", font=self.font, fill=0)
            self.show(image, data["screen"] == "list", False)
            self.last = data.copy()
            self.last_volume = None
            return
        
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
        
        # Use partial refresh for music screen to speed up volume changes
        is_music = True
        self.show(image, False, is_music)
        self.last = data.copy()
        self.last_volume = volume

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
