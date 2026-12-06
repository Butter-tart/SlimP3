# 🎵 Spotify Integration for SlimP3

## ⚠️ BETA - Lightweight Implementation

This is a **light streaming integration** for Spotify on SlimP3. It provides:
- ✅ Search Spotify library
- ✅ Browse search results
- ✅ Track info display
- ⏳ Playback (requires additional setup)

---

## What It Is

SlimP3 can now **search and browse Spotify** directly on your device! Find songs, artists, and playlists without leaving the player.

```
Menu → Spotify → [Search Results]
```

---

## Setup Required

### 1. Create Spotify Developer Account

1. Go to https://developer.spotify.com
2. Sign in (create account if needed)
3. Create a new application
4. Accept terms and get your credentials:
   - **Client ID**
   - **Client Secret**

### 2. Install Spotipy Library

On your Pi:
```bash
pip install spotipy
```

### 3. Configure Credentials

**Option A: Environment Variables**
```bash
export SPOTIFY_CLIENT_ID="your_client_id"
export SPOTIFY_CLIENT_SECRET="your_client_secret"
systemctl --user restart slimp3
```

**Option B: Credentials File**
Create `~/.config/slimp3/spotify_creds.json`:
```json
{
  "client_id": "your_client_id",
  "client_secret": "your_client_secret"
}
```

Then restart:
```bash
systemctl --user restart slimp3
```

---

## Usage

### Search for Music

1. **Press Select** (menu)
2. **Go to Spotify** (new menu item)
3. **Search results appear**
4. Use UP/DOWN to browse
5. Press PLAY to select track

### View Track Details

Selected track shows:
- Song title
- Artist name
- Album name
- Duration
- Popularity

---

## Current Limitations

⏳ **Playback Integration**
- Requires additional MPD configuration
- Can't direct-play Spotify yet
- Need Spotify Premium for full features

⏳ **Device Control**
- Search requires app or PC initially
- Full keyboard input not implemented

⏳ **Offline Mode**
- Requires internet connection
- Streaming not available without WiFi

---

## Technical Details

### Files Created

**`spotify_source.py`** (9.1 KB)
- `SpotifyAuth` - Handle authentication
- `SpotifyPlayer` - Search and track management
- `SpotifySource` - Integration layer

**`spotify_app.py`** (4.6 KB)
- `SpotifyApp` - Menu app for browsing
- Display and control logic

### Architecture

```
Spotify API
  ↓
spotipy library
  ↓
SpotifySource (wrapper)
  ↓
SpotifyApp (menu display)
  ↓
Your Device
```

---

## Getting Spotify API Credentials

### Step-by-Step Guide

1. **Go to Developer Dashboard**
   - https://developer.spotify.com/dashboard

2. **Login or Create Account**
   - Use your Spotify account
   - Create if you don't have one

3. **Create Application**
   - Click "Create an App"
   - Accept terms
   - Give it a name (e.g., "SlimP3")
   - Accept Spotify terms
   - Create

4. **Get Credentials**
   - Copy "Client ID"
   - Show "Client Secret"
   - Save both safely

5. **Configure SlimP3**
   - Add to env file or creds JSON
   - Restart service
   - Test from device

---

## Privacy & Security

✅ **Local Authentication**
- Credentials stored locally
- Not sent to SlimP3
- Your data, your control

✅ **Spotify Terms**
- Uses official API
- Respects Spotify's terms of service
- Personal use only

✅ **No Tracking**
- SlimP3 doesn't track
- Spotify tracks your listening (as usual)
- Complete local privacy

---

## Future Enhancements

Possible additions:
- Direct Spotify playback (Premium required)
- Playlist browsing
- Saved tracks integration
- Listening history sync
- Offline cache support
- Full keyboard search

---

## Troubleshooting

### "Spotify not configured"
```bash
# Check credentials file exists
ls ~/.config/slimp3/spotify_creds.json

# Or check environment variables
echo $SPOTIFY_CLIENT_ID
echo $SPOTIFY_CLIENT_SECRET
```

### "Connection failed"
```bash
# Verify credentials are correct
# Test with curl:
curl -X POST https://accounts.spotify.com/api/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=YOUR_ID&client_secret=YOUR_SECRET"
```

### "spotipy not installed"
```bash
pip install spotipy
systemctl --user restart slimp3
```

### Search returns no results
- Check internet connection
- Verify query spelling
- Try different search terms

---

## Limitations vs Full Spotify

| Feature | SlimP3 | Spotify App |
|---------|--------|------------|
| Search | ✅ | ✅ |
| Browse | ✅ | ✅ |
| View Info | ✅ | ✅ |
| Play Songs | ⏳ | ✅ |
| Offline Mode | ❌ | ✅ (Premium) |
| Download | ❌ | ✅ (Premium) |
| Full Control | ❌ | ✅ |

---

## Why Light Integration?

A full Spotify player would require:
- Premium account (or ads)
- Complex playback authorization
- Heavy bandwidth usage
- Large library sync
- Constant internet connection

The light version:
- Works without Premium
- Low bandwidth
- Browse when you want
- Keep local music as primary

---

## Next Steps

1. Create Spotify developer account
2. Get Client ID and Secret
3. Add credentials to Pi
4. Restart service
5. See Spotify in menu!

```bash
# Quick setup on Pi:
mkdir -p ~/.config/slimp3
cat > ~/.config/slimp3/spotify_creds.json << 'EOF'
{
  "client_id": "YOUR_CLIENT_ID",
  "client_secret": "YOUR_CLIENT_SECRET"
}
EOF

systemctl --user restart slimp3
```

---

## Status

✅ Search implemented
✅ Browse results
✅ Track info
⏳ Full playback
⏳ Offline sync

**Light version ready for testing!** 🎵

---

**Extend your music beyond local files with Spotify!** 🌐
