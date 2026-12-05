# Audiobook Player for SlimP3

SlimP3 now includes a dedicated audiobook player app that lets you manage and listen to audiobooks directly on your device.

## Setup

### Create the Audiobook Library Directory

```bash
mkdir -p ~/Music/Audiobooks
```

### Supported Formats

The audiobook player supports the following audio formats:
- **M4B** (iTunes audiobook format) - recommended
- **M4A** (AAC audio)
- **MP3** (MPEG audio)
- **FLAC** (Free Lossless Audio Codec)
- **OGG** (Ogg Vorbis)
- **WAV** (Waveform Audio)

### Adding Audiobooks

1. Copy your audiobook files to `~/Music/Audiobooks`
2. Use the network share from Windows/Android to transfer files:
   - On Windows: Open `\\PI_ADDRESS\SlimP3` in File Explorer
   - On Android: Use a file manager with SMB support
3. The audiobook library automatically scans for new files on startup

## Using the Audiobook Player

### Opening the Audiobook App

1. Press **Select** (menu button) to open the app menu
2. Use the D-pad up/down to navigate to **Audiobook**
3. Press the **South face button** (A) to enter the audiobook library

### Selecting an Audiobook

- Use **D-pad up/down** to scroll through your audiobook library
- Each audiobook displays its title and author (if available in metadata)
- Press the **South face button** (A) to start playing
- Press the **East face button** (B) to return to the app menu

### Playback Controls

While playing an audiobook, you can use these controls:

| Button | Action |
| --- | --- |
| South face button (A) | Play / pause |
| D-pad left/right (◄►) | Previous / next track |
| D-pad up/down (▲▼) | Volume decrease / increase |
| East face button (B) | Return to library |
| Left shoulder (LB) | Shuffle (from music settings) |
| Right shoulder (RB) | Repeat (from music settings) |

### Display Information

The audiobook player shows:
- **Title:** Name of the audiobook
- **Author:** Narrator or author (extracted from metadata)
- **Playback State:** Current playback status (PLAY, PAUSE, STOP)
- **Duration:** Total length of the audiobook in HH:MM:SS format

## Metadata Extraction

SlimP3 automatically extracts audiobook metadata using `ffprobe`:

- **Title:** Read from the file's `title` tag or falls back to filename
- **Author:** Read from the file's `artist` tag (best for audiobooks)
- **Duration:** Total duration in seconds

If your audiobook files lack metadata tags, the filename will be used as the title.

### Adding Metadata Tags (Optional)

You can add or edit metadata tags using `ffmpeg`:

```bash
ffmpeg -i input.m4b -metadata title="Book Title" -metadata artist="Author Name" -codec copy output.m4b
```

## Features

- **Resume Playback:** SlimP3 remembers which audiobook you were last playing
- **Offline Support:** No internet required after audiobooks are on the device
- **MPD Integration:** Uses the existing MPD service for high-quality audio playback
- **Low Power:** E-ink display refreshes only when information changes
- **Volume Control:** Independent from the system volume (MPD-managed)

## Playback State

The audiobook player saves your position using the same MPD service as the music player:
- Paused audiobooks resume from where you left off
- Current playback state is preserved across reboots
- Multiple audiobooks can be queued if needed

## Troubleshooting

### No audiobooks found

- Ensure audiobook files are in `~/Music/Audiobooks`
- Supported formats: `.m4b`, `.m4a`, `.mp3`, `.flac`, `.ogg`, `.wav`
- Check the service logs: `journalctl --user -u slimp3 -f`

### Metadata not showing

- Install `ffprobe` if missing: `sudo apt install ffmpeg`
- Verify metadata with: `ffprobe -show_entries format_tags input.m4b`
- Use ffmpeg to add tags if needed (see section above)

### Playback issues

- Verify the audiobook is a valid audio file: `file audiobook.m4b`
- Check MPD status: `mpc -h 127.0.0.1 -p 16600 status`
- Restart the player: `systemctl --user restart slimp3`
- Check audio output: `wpctl status` (should show Bluetooth headphones)

### Audiobooks not playing

- Ensure headphones are connected and paired
- Check if MPD is running: `systemctl --user status slimp3-mpd`
- Try restarting MPD: `systemctl --user restart slimp3-mpd`
- Review logs: `journalctl --user -u slimp3-mpd -e`

## Tips

1. **Large Audiobooks:** Split very large audiobooks into chapters for easier navigation
2. **Naming Convention:** Use consistent naming like "Author - Title.m4b" for better organization
3. **Bluetooth Audio:** Ensure your Bluetooth headphones are set as the default audio output
4. **Volume Management:** Use MPD's volume control, not just the headphone's physical volume
5. **Battery Life:** Audiobook playback doesn't use the display much, so battery life is excellent

## Controls Quick Reference

```
App Menu:
  Select (menu) → Open app menu
  Up/Down → Navigate apps
  A (South) → Open audiobook library
  B (East) → Return to menu

Library:
  Up/Down → Scroll audiobooks
  A (South) → Play selected audiobook
  B (East) → Return to menu

Playing:
  A (South) → Play/pause
  ◄► (D-pad L/R) → Previous/next track
  ▲▼ (D-pad U/D) → Volume down/up
  B (East) → Return to library
```
