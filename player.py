"""Playback, controller actions, and library synchronization."""

from .mpd import fields, files


def initialize_volume(client, marker):
    """Set a conservative volume on the first successful startup only."""
    if not marker.exists():
        client.command("setvol", 25)
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.touch()


def sync_library(client):
    """Append newly discovered tracks, preserving the existing queue and state."""
    library = files(client.command("listallinfo"))
    queued = set(files(client.command("playlistinfo")))
    was_empty = not queued
    for path in library:
        if path not in queued:
            client.command("add", path)
            queued.add(path)
    if was_empty and queued:
        client.command("play")
    return len(queued)


def perform(client, action):
    status = fields(client.command("status"))
    if action == "play_pause":
        if status.get("state") == "play":
            client.command("pause", 1)
        elif status.get("state") == "pause":
            client.command("pause", 0)
        else:
            client.command("play")
    elif action == "next":
        client.command("next")
    elif action == "previous":
        client.command("previous")
    elif action in ("volume_up", "volume_down"):
        volume = int(status.get("volume", "-1"))
        if volume < 0:
            raise ValueError("MPD volume control is unavailable")
        delta = 5 if action == "volume_up" else -5
        client.command("setvol", max(0, min(100, volume + delta)))
    elif action == "shuffle":
        client.command("random", 0 if status.get("random") == "1" else 1)
    elif action == "repeat":
        client.command("repeat", 0 if status.get("repeat") == "1" else 1)
    elif isinstance(action, tuple) and action[0] == "play_song":
        # Play a specific song from the library
        song_path = action[1]
        # Find the song in the queue by its path
        playlist = client.command("playlistinfo")
        song_id = None
        for entry in playlist:
            if entry.startswith("file:"):
                file_path = entry[5:].strip()
                if file_path == song_path:
                    # Found it, now get its ID
                    for line in playlist:
                        if line.startswith("Id:"):
                            song_id = line[3:].strip()
                            break
                    break
        
        if song_id is not None:
            # Play the song by ID
            client.command("playid", song_id)
        else:
            raise ValueError(f"Song not found in queue: {song_path}")
    else:
        raise ValueError("Unknown action: " + action)


def snapshot(client):
    status = fields(client.command("status"))
    song = fields(client.command("currentsong"))
    return {
        "state": status.get("state", "stop"),
        "title": song.get("title") or song.get("file", "").rsplit("/", 1)[-1] or "No music yet",
        "artist": song.get("artist", "Unknown artist"),
        "album": song.get("album", ""),
        "volume": status.get("volume", "-1"),
        "shuffle": status.get("random") == "1",
        "repeat": status.get("repeat") == "1",
        "count": status.get("playlistlength", "0"),
    }
