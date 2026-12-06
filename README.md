# SlimP3

A pocket-sized, offline music player for a Raspberry Pi Zero 2 WH, Waveshare 2.13-inch **V4** e-paper display, Bluetooth headphones, and an 8BitDo Zero 2. Music lives on the microSD card; Wi-Fi is only needed to add songs or administer the device.

## Features

- Resumable MPD playback, software volume, shuffle and repeat. The first launch sets MPD volume to 25%; later launches retain the saved volume.
- Automatic library scan every 90 seconds; newly discovered songs are added to the existing queue without interrupting playback. An empty queue starts when music first appears.
- Track, artist, album and playback state on e-paper. The screen only refreshes when visible information changes.
- Controller reconnect and optional headphone reconnect. Pairing is a one-time manual step.
- Password-protected Windows/Android network share, with no cloud or account.
- Optional deliberate shutdown shortcut; see below before enabling.
- Background Git update checks: the screen shows `UPDATE` when the tracked branch has newer commits; nothing is installed automatically.
- On-device apps: Music, Clock, System Status, Bluetooth Status, Updates, and Settings. Music continues playing while another app is open.
- **Spotify browser:** search and browse Spotify's music library directly on your device (optional, requires Spotify developer account).

## Hardware and first boot

1. Mount the Waveshare **2.13-inch V4** HAT on the Pi's 40-pin header, taking care to align pin 1. This project uses Waveshare's V4 driver and the HAT's standard SPI wiring, not other 2.13-inch variants.
2. Flash **Raspberry Pi OS Lite Bookworm** using Raspberry Pi Imager. Set a username and password, enable SSH, and configure your home Wi-Fi in the Imager. Start the Pi from a reliable 5 V USB power bank connected to the Pi's power input. Do not disconnect power while it is running.
3. Connect to the Pi from **Windows PowerShell**, replacing `YOUR_USER` and `PI_ADDRESS` with the username and hostname or IP you configured in Raspberry Pi Imager:

   ```powershell
   ssh YOUR_USER@PI_ADDRESS
   ```

4. On the Pi, clone the repository and run the installer:

   ```sh
   sudo apt update && sudo apt install -y git
   git clone https://github.com/Butter-tart/SlimP3.git ~/SlimP3
   cd ~/SlimP3
   bash install.sh
   ```

5. Follow the prompts to pair the controller and headphones and optionally set up the music share. The Bluetooth step opens `bluetoothctl` and shows the commands to enter. You'll need each device's pairing mode and Bluetooth address. The share step asks you to choose a Samba password.
6. When the installer finishes, run `sudo reboot`. After reboot, turn on your headphones and controller.

The installer installs the required OS packages without automatically installing extra recommended packages, enables SPI and the required groups, downloads Waveshare's driver, and enables per-user audio and SlimP3 services with lingering. Even without recommendations, MPD and Bluetooth audio have many required dependencies, so the first installation may take time. It writes named systemd units under your user account, links the checkout at `~/.local/share/slimp3/python/slimp3`, and preserves existing SlimP3 configuration files. Use a project/home path without spaces. Keep the project directory in place because the service runs from it.

You can skip either guided step and run `bash ~/SlimP3/setup.sh` later. An existing share named `SlimP3` is never overwritten; inspect it with `sudo testparm -s --section-name=SlimP3`. The guided share setup changes Samba's configuration and starts its service; it is intended for a trusted home network. Controller shutdown remains an optional manual step below. If the installer is run without an interactive terminal, guided setup is skipped.

After reboot, check `systemctl --user status slimp3 slimp3-mpd pipewire-pulse wireplumber` and `journalctl --user -u slimp3 -f`. The first display refresh and controller access require working SPI and the new group memberships. MPD restores an interrupted session paused; press play to resume it. Display and audio have not been tested on every Pi OS release; Bookworm is the intended starting point.

## Pair Bluetooth

Pair the headphones and controller separately with `bluetoothctl`. Put each in pairing mode according to its manual. For the controller, use **D-input gamepad mode**, not keyboard mode. In `bluetoothctl`:

```text
power on
agent on
default-agent
scan on
# Wait for your device and note its address; then:
scan off
pair AA:BB:CC:DD:EE:FF
trust AA:BB:CC:DD:EE:FF
connect AA:BB:CC:DD:EE:FF
exit
```

Repeat with the other device's address. Replace the example address with the actual one. The controller typically reconnects when switched on after it is trusted; the exact button layout and reconnection behavior depend on its firmware and mode.

The guided setup saves your paired and trusted headphones' address for reconnection. If you skip it, run `bash ~/SlimP3/setup.sh` later, or edit `~/.config/slimp3/env` and set `SLIMP3_HEADPHONES=AA:BB:CC:DD:EE:FF` to **your headphones'** address. Restart with `systemctl --user restart slimp3` after changes. SlimP3 tries to reconnect them every 30 seconds; they must be powered on and available. PipeWire/WirePlumber select the Bluetooth audio output. If sound comes from the wrong output or nowhere, inspect `wpctl status`, then use `wpctl set-default ID` with the headphone **sink** ID. Test playback at a low volume: MPD's volume and the headphones' own volume may be separate. Pair and test both devices together before building the enclosure. Playback is not automatically paused when the headphones disconnect, so pause it yourself if needed.

## Apps and controls

Press and release **Select** to open the app menu. Use the D-pad up/down to move, the south face button to open an app, and the east face button to return to the menu (or from the menu to Music). Choose **Music** to return to the player. Button positions depend on the controller mode; check the Linux event mapping if they differ.

- **Music:** normal playback controls below.
- **Audiobook:** play audiobooks from `~/Music/Audiobooks`.
- **Listening Companion:** track your listening history with VIBE, your personal music companion. View stats, top tracks, and listening streaks.
- **Clock:** local Pi time and date, refreshed when the minute changes. Set the Pi's timezone with `sudo raspi-config`; offline clock accuracy depends on the system clock.
- **System Status:** uptime, CPU temperature and free space in the Pi user's home filesystem, sampled about every 30 seconds. This is not a battery gauge.
- **Bluetooth Status:** whether SlimP3 sees the controller and the configured headphones. Headphone status is sampled about every 30 seconds; configure the address as described above.
- **Spotify** (optional): search and browse Spotify's music library. Requires `spotipy` library and a Spotify developer account. See the [Spotify setup guide](SPOTIFY.md) for configuration.
- **Updates:** check and install software updates directly from your device.
- **Settings:** toggle shuffle or repeat, or select volume down/up. These are MPD playback settings; a running MPD service is required.

The menu is available even if MPD is disconnected, but playback and the settings actions require MPD. Music continues in the background when switching apps. E-paper refreshes only when visible information changes. Menu lists use the V4 driver's partial-refresh mode after an initial full refresh; after 10 partial updates and when leaving a list, a full refresh helps reduce ghosting. Other screens continue to use full refreshes.

### Music controls

| Input in D-input mode | Action |
| --- | --- |
| South face button | Play / pause |
| D-pad left / right | Previous / next |
| D-pad up / down | Volume - / + (5%) |
| Left shoulder | Toggle shuffle |
| Right shoulder | Toggle repeat |
| Select, released | Open app menu |
| East face button | Back to menu from another app |
| Start + Select, held 3 seconds | Safe shutdown, **only after optional authorization below** |

Button names on the controller may differ from Linux's button labels. This maps Linux `BTN_SOUTH`, `BTN_EAST`, `BTN_TL`, `BTN_TR`, `BTN_START`, `BTN_SELECT`, D-pad buttons, `ABS_HAT0X/Y`, or the left analog axes `ABS_X/Y`. It intentionally ignores keyboard mode and other controllers. If detection fails, run `sudo evtest` (install `evtest` if necessary) to check the device name and events; change `SLIMP3_CONTROLLER` in the env file if the name does not contain `8BitDo`. Check that the selected name uniquely identifies the controller.

### Optional controller shutdown

SlimP3 calls `sudo -n /usr/bin/systemctl poweroff` on the long press. It **will not work** unless you authorize that exact command for your Pi user. This grants that user the ability to power off the entire Pi without a password. If that is acceptable, run `sudo visudo -f /etc/sudoers.d/slimp3-power` and add the following line, replacing `YOUR_USERNAME` with your actual Linux username:

```text
YOUR_USERNAME ALL=(root) NOPASSWD: /usr/bin/systemctl poweroff
```

Save and exit; `visudo` checks the syntax. Otherwise use `sudo systemctl poweroff` over SSH. Wait until the Pi has shut down before unplugging it. A common power bank has no way to detect a completed shutdown, so it may stay on.

## Add songs from Windows or Android

The player watches `~/Music/SlimP3` via periodic MPD scans. Folders are fine; MP3 and other formats supported by your MPD build can be used. Copy complete files before expecting them to appear. Avoid copying over an actively playing file. Newly added tracks are appended to the queue after the next scan (allow up to 90 seconds plus scan time). Deleting files is reflected after the next scan; MPD manages missing queue entries. File transfers and playback are local; no internet is required after setup.

Choose Wi-Fi music sharing during the guided setup, or run `bash ~/SlimP3/setup.sh` to enable it later. On Windows, open `\\PI_ADDRESS\SlimP3` in File Explorer, replacing `PI_ADDRESS` with the Pi's hostname or IP address. On Android, use a file manager with SMB support and connect to the same host and share. Sign in with the Pi username and the Samba password chosen during setup. If hostname discovery fails, find the Pi's address with `hostname -I` and use the IP instead. Do not expose Samba to the internet or use this share on an untrusted network.

## Spotify integration (optional)

SlimP3 can browse and search Spotify's music library directly from your device. This feature is optional and requires setup.

**Quick setup:**

1. Install the Spotify library:
   ```sh
   pip install spotipy
   ```

2. Create a Spotify developer account at https://developer.spotify.com and register an application to get your Client ID and Client Secret.

3. Configure your credentials. Choose one option:

   **Option A: Environment variables**
   ```sh
   export SPOTIFY_CLIENT_ID="your_client_id"
   export SPOTIFY_CLIENT_SECRET="your_client_secret"
   systemctl --user restart slimp3
   ```

   **Option B: JSON file**
   ```sh
   mkdir -p ~/.config/slimp3
   cat > ~/.config/slimp3/spotify_creds.json << 'EOF'
   {
     "client_id": "your_client_id",
     "client_secret": "your_client_secret"
   }
   EOF
   systemctl --user restart slimp3
   ```

4. The Spotify app will appear in your menu. Use UP/DOWN to browse results and PLAY to select a track.

For detailed setup instructions and troubleshooting, see [SPOTIFY.md](SPOTIFY.md).

## Updates

SlimP3 checks its Git checkout's tracked remote branch at startup and every six hours after a successful check. If offline or a check fails, it retries in ten minutes; playback continues. A successful check fetches Git objects when the branch differs, but does not change your files or install updates. The screen displays `UPDATE` when the tracked branch contains commits not in your checkout; the service log also reports the result. If the check fails, the last successful indicator is retained until the next successful check.

An internet connection and a full Git clone with a configured upstream branch are required. A copied folder, shallow clone, detached HEAD, missing upstream, inaccessible remote or private repository requiring interactive credentials cannot be checked; inspect `journalctl --user -u slimp3` for details.

To update, connect over SSH, check for local changes, and use a fast-forward-only pull:

```sh
cd ~/SlimP3
git status
git pull --ff-only
systemctl --user restart slimp3
```

Resolve or back up local changes first. If the pull reports diverged branches, inspect the history rather than forcing it. Read the updated documentation for any additional installation steps; restarting interrupts playback. If upgrading an older install that ran `python3 -m slimp3` from the checkout directory, rerun `bash install.sh` once after pulling to fix the service's Python package path.

## Troubleshooting

- **SSH disconnects during installation:** reconnect and check whether the installer or `apt` is still running before starting it again. Don't run two package installations at once or remove package-manager lock files. A disconnect can also indicate unreliable Wi-Fi or power; skipping recommendations does not repair the connection. If package installation reports an interrupted `dpkg`, follow its recovery instructions once no package process is running.
- **No sound:** check the headphone is connected in `bluetoothctl`, check `wpctl status`, choose the correct sink and try `mpc -h 127.0.0.1 -p 16600 status`. The system MPD service, if present, is separate from SlimP3's MPD on port 16600.
- **Display issue:** verify the exact V4 model, HAT orientation, SPI and `gpio`/`spi` groups. For audio-only troubleshooting, set `SLIMP3_DISPLAY=console` in the env file and restart the player. The e-paper retains its last image when power is removed.
- **Controller issue:** check pairing/trust, D-input mode, the Linux event mapping and `input` group. `journalctl --user -u slimp3` shows discovery and errors.
- **Songs missing:** ensure the share points to the same music directory as `~/.config/slimp3/mpd.conf`. Check logs and allow the scan to finish. For a manual scan, run `mpc -h 127.0.0.1 -p 16600 update`; SlimP3 will pick up files on its next scheduled scan.
- **Services:** `systemctl --user restart slimp3-mpd slimp3` restarts playback services; check `journalctl --user -u slimp3-mpd -u slimp3 -e` for failures.

## Development

Run the hardware-independent Python tests from the checkout's parent directory with `python -m unittest discover -s slimp3/tests -v` (the checkout directory must be named `slimp3` for imports), and run `bash tests/test_setup.sh` and `bash tests/test_install.sh` from the checkout. The shell tests mock system commands and do not change Samba or Bluetooth. Real installation, Bluetooth, e-paper, controller mappings, power usage, and Samba transfers require testing on the target Pi.
