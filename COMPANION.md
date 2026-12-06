# SlimP3 Listening Companion

A breakthrough music listening companion that creates a personalized, immersive listening experience for your SlimP3 music player. The companion tracks your musical journey, responds to what you're listening to, and seamlessly transitions between different digital environments based on your music and mood.

## Overview

The Listening Companion is designed to grow with your listening habits, creating a unique personality over time. It:

- **Tracks every listen** - Records detailed statistics about every song you play
- **Adapts to your music** - Automatically suggests environments based on genre and energy
- **Creates immersive spaces** - Transitions you through 5 unique digital environments
- **Responds to your mood** - Reacts to track energy and your listening patterns
- **Grows with you** - Learns and personalizes based on your listening history

## Environments

The companion guides you through five distinct digital spaces, each with its own vibe:

### 🎵 Record Shop
The dusty vinyl collection. Perfect for discovering and browsing music. Moods: discovering, browsing, focused.

### 🏙️ Downtown
City streets and energy. High-energy environment for active listening. Moods: energized, moving, vibrant.

### 🌊 By the Lake
Peaceful waterside retreat. Calm, reflective space. Moods: calm, reflective, serene.

### 🌙 Night Drive
Late night cruising vibes. Introspective and dreamy. Moods: introspective, dreamy, contemplative.

### 🎧 Studio
Music creation space. Creative and focused. Moods: creative, focused, inspired.

## Features

### Listen Tracking
Every track you play is automatically logged with:
- Track title, artist, and album
- Play count and total listening time
- Skip detection (marked if skipped before 30 seconds)
- Timestamp of each listen
- Daily statistics

### Top Tracks & Artists
View your most-played songs and favorite artists:
- Filtered by time period (default: last 7 days)
- Sortable by play count and total time
- Accessible from the Companion app

### Energy Detection
The companion intelligently estimates music energy:
- **Low energy (chill):** Lofi, ambient, relaxation music → By the Lake
- **High energy (intense):** Rock, metal, punk → Downtown or Studio
- **Moderate energy:** Most genres → Record Shop

### Automatic Idle Mode
After 5 minutes of inactivity, the companion automatically enters its own mode where you can:
- Browse your listening statistics
- Rotate through environments
- View top tracks and artists
- Reconnect with your music journey

You can also manually open the Companion from the app menu at any time.

### Persistent Storage
All data is stored locally in SQLite:
- Location: `~/.config/slimp3/listens.db`
- No cloud upload, no tracking servers
- Full privacy and control

## Usage

### Opening the Companion

1. **From the Menu:** Press Select (menu button) on your 8BitDo controller
2. **From the App List:** Navigate to "Companion" and press the south face button (play button)
3. **Automatic:** After 5 minutes of idle music playback, the companion takes over

### Navigating the Companion

- **Up/Down (D-Pad):** Cycle through companion screens
  - Overview: Current environment and session stats
  - Top Tracks: Your most-played songs this week
  - Top Artists: Your favorite artists this week
  - Environment: Current space details and rotation info

- **Left/Right (D-Pad):** Rotate between environments
- **Back (East Button):** Return to the Music app
- **Play (South Button):** Interact with the current screen

### Understanding Your Stats

**Overview Screen:**
- **Environment:** Current space with emoji
- **Songs Today:** How many tracks you've played in this session
- **Mood:** Detected mood based on music energy
- **Streak:** Consecutive days of listening (tracks your engagement)

**Top Tracks:**
Displays your most-played songs from the last 7 days, ordered by play count

**Top Artists:**
Shows your favorite artists ranked by number of plays

## Database Schema

### Listens Table
Stores every individual listen event:
```
id: Unique listen ID
track_path: File path in the music library
title: Track title
artist: Artist name
album: Album name
listened_at: Timestamp
duration_seconds: How long you listened
skip: Whether the track was skipped
```

### Track Stats Table
Aggregated statistics per track:
```
track_path: Primary key
title, artist, album: Metadata
play_count: Total plays
skip_count: Total skips
total_listen_time: Total seconds listened
last_played: Most recent play timestamp
favorite: User-flagged favorites (future feature)
```

### Daily Stats Table
Daily listening summary:
```
date: YYYY-MM-DD
track_count: Unique tracks played
total_time: Total seconds listened
environments: JSON list of environments visited
```

### Companion State Table
Persistent companion configuration:
```
key: State key
value: State value (JSON for complex data)
```

Tracks:
- `current_environment`: Active environment
- `listening_streak`: Consecutive listening days
- `mood`: Detected mood

## Technical Details

### Classes

#### ListenDatabase
Manages SQLite operations and querying.

**Key methods:**
- `log_listen(track_path, title, artist, album, duration, skipped)` - Record a listen
- `get_top_tracks(days=7, limit=10)` - Get most-played tracks
- `get_top_artists(days=7, limit=10)` - Get favorite artists
- `get_daily_stats(date)` - Get stats for a specific day
- `set_companion_state(key, value)` - Store state
- `get_companion_state(key, default)` - Retrieve state

#### CompanionState
Manages the companion's environment, mood, and interactions.

**Key methods:**
- `rotate_environment()` - Move to next environment
- `suggest_environment_for_track(music_data)` - Choose environment based on track
- `update_activity()` - Record user activity (prevents idle mode)
- `should_enter_companion_mode(idle_seconds)` - Check if should auto-activate
- `get_environment_data()` - Get current environment info
- `get_reaction_message(music_data, energy_level)` - Generate personalized message

#### CompanionTracker
Tracks track changes and auto-logs listens.

**Key methods:**
- `update(music_data)` - Update with current playback state
- Automatically logs listens when tracks change
- Marks skips if track played less than 30 seconds

### Integration with Menu

The companion is integrated as an app in the main menu system:

1. Added to `APPS` tuple in `menu.py`
2. Companion screen handling in `Menu.handle()` method
3. Rendering in `Menu.frame()` method with environment-aware displays
4. Auto-transition logic (5-minute idle detection)

### Energy Estimation

The `estimate_energy_level()` function uses keyword matching:
- **High energy (0.9):** fast, intense, hard, punk, metal, rock
- **Energetic (0.7):** energetic, pop, dance, funk, upbeat
- **Moderate (0.5):** indie, alternative, pop, default
- **Chill (0.2):** chill, lofi, ambient, sleep, relax

## Privacy & Data

✅ **All data is stored locally** on your Raspberry Pi in `~/.config/slimp3/listens.db`

✅ **No cloud services** - No tracking, no analytics sent anywhere

✅ **No external dependencies** - Uses only SQLite, which is included in Python

✅ **Full control** - You can delete the database anytime to reset companion data

## Future Enhancements

Planned features for the listening companion:

- 🎨 **ASCII Art Environments** - Visual representation of each space
- 🎵 **Mood-based Playlists** - Auto-generate playlists matching detected mood
- 🏆 **Achievements** - Unlock badges for listening milestones
- 📊 **Weekly Digest** - Summary of your listening week
- 🎧 **Shared Profiles** - Share your listening habits (optional)
- 🌈 **Dynamic Reactions** - More personalized messages based on listening patterns
- 💾 **Export Stats** - Download listening history as CSV/JSON
- 🔔 **Notifications** - Get updates on the e-paper display

## Development

### Running Tests

```bash
# From the SlimP3 directory
python -m unittest discover -s slimp3/tests -p test_listening_companion.py -v
```

### Test Coverage

- 21 unit tests covering:
  - Database operations (CRUD, stats, state)
  - Companion state transitions
  - Track change detection and skip marking
  - Energy level estimation
  - Environment suggestion logic

### Adding Custom Reactions

Modify the `get_reaction_message()` method in `CompanionState` to personalize responses:

```python
def get_reaction_message(self, music_data, energy_level):
    artist = music_data.get("artist", "Unknown")
    title = music_data.get("title", "Untitled")
    
    reactions = [
        f"Vibing to '{title}' by {artist}",
        f"Love this energy from {artist}",
        # Add your own reactions here
    ]
    
    import random
    return random.choice(reactions)
```

### Adding New Environments

Add to the `ENVIRONMENTS` dict in `listening_companion.py`:

```python
ENVIRONMENTS = {
    "your_environment": {
        "title": "Display Name",
        "emoji": "🎨",
        "description": "Brief description",
        "moods": ["mood1", "mood2"],
    },
}
```

Then update `suggest_environment_for_track()` to trigger your new environment:

```python
if any(word in title for word in ["keyword1", "keyword2"]):
    return "your_environment"
```

## Troubleshooting

### No data appears in Companion

1. Check that listens.db exists: `ls ~/.config/slimp3/listens.db`
2. Play several songs and wait a few seconds for logging
3. The database requires at least one full track to register (10 second minimum)

### Wrong environment suggestions

The companion uses simple keyword matching. If you want to influence suggestions:
- Include relevant keywords in your ID3 tags (Genre field works best)
- Manually rotate environments with Left/Right D-Pad

### Database file locked error

This typically happens on Windows during testing. Close other instances and retry.

## Contributing

Improvements and new features are welcome! Consider:

- More sophisticated mood detection
- Integration with external APIs for genre detection
- Database optimization for large music libraries
- Mobile web dashboard for stats viewing
- Visualization of listening patterns over time

## License

Part of the SlimP3 project. See main README for license details.

---

**Created with ❤️ for music lovers who want their player to know them.**

The Listening Companion transforms your SlimP3 from a simple music player into a personal music curator that understands and celebrates your unique taste.
