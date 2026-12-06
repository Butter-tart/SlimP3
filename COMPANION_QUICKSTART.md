# Quick Start: Listening Companion

Your SlimP3 now includes a smart listening companion that learns from your music taste and creates an immersive experience.

## First Time Setup

**No setup required!** The companion automatically initializes when you first run SlimP3.

The database will be created at: `~/.config/slimp3/listens.db`

## Using the Companion

### Open It

1. **Automatic mode** (easiest): Just listen to music. After 5 minutes of idle playback, the companion takes over.

2. **Manual mode**: 
   - Press **Select** to open the app menu
   - Navigate to **Companion**
   - Press the **play button** (south face button)

### Navigate

| Controller | Action |
|-----------|--------|
| **D-Pad Up/Down** | Switch between screens (Overview → Top Tracks → Top Artists → Environment) |
| **D-Pad Left/Right** | Rotate to a different environment |
| **Back (East)** | Return to music player |

### What You'll See

**Overview Screen:**
```
🎵 Record Shop
Songs today: 7
Mood: energized
Streak: 3 days
```

**Top Tracks Screen:**
Your 5 most-played songs this week

**Top Artists Screen:**
Your favorite artists ranked

**Environment Screen:**
Current space info + tips to rotate environments

## Environments

As you listen, the companion automatically suggests environments based on your music:

- 🎵 **Record Shop** - Discovering and browsing (default)
- 🏙️ **Downtown** - Energetic and moving
- 🌊 **By the Lake** - Calm and reflective
- 🌙 **Night Drive** - Introspective and dreamy
- 🎧 **Studio** - Creative and focused

The companion learns your preferences over time and suggests environments intelligently.

## Your Data

✅ Everything stays on your Raspberry Pi
✅ No cloud, no tracking
✅ You have full control

**Database location:** `~/.config/slimp3/listens.db`

## Viewing Statistics

The companion tracks:
- Every song you play (title, artist, album)
- How many times each song is played
- Total listening time per track
- Skip patterns
- Mood and energy levels

Access these stats anytime from the Companion app:
- Press Select → Companion
- Use Up/Down to navigate to "Top Tracks" or "Top Artists"

## Tips

1. **Build your history** - The companion gets smarter the more you listen. Start with a few days of normal music browsing.

2. **Manual environment rotation** - You can override auto-suggestions by pressing Left/Right on the environment screen.

3. **Multiple devices** - If you sync music between devices, the listening history remains on your Pi.

4. **Reset data** - To start fresh: `rm ~/.config/slimp3/listens.db` then restart SlimP3

## Energy Detection

The companion detects music energy automatically:
- **Chill music** (lofi, ambient) → By the Lake 🌊
- **High-energy** (rock, metal) → Downtown or Studio 🏙️
- **Moderate** (most genres) → Record Shop 🎵

## Next Steps

- **Explore different environments** - Rotate through all 5 spaces
- **Build your listening streak** - Come back every day
- **Check your top tracks** - See what's really been in rotation
- **Let it learn** - The more you listen, the smarter it gets

---

For detailed documentation, see [COMPANION.md](./COMPANION.md)
