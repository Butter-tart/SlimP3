# SlimP3 Spotify Deployment Guide

## Overview

This guide walks you through deploying the new Spotify integration to your SlimP3 device. The process takes approximately 10-15 minutes total.

## Prerequisites

- SlimP3 device running and connected to WiFi
- SSH access to your Pi
- Spotify account (free or premium)

## Step 1: Update Your SlimP3

Pull the latest changes from GitHub:

```bash
ssh your_username@pi_address
cd ~/SlimP3
git pull origin main
systemctl --user restart slimp3
```

**Verification:** Check that there are no errors:
```bash
journalctl --user -u slimp3 -n 20
```

Expected log entry:
```
INFO slimp3 Listening Companion initialized
INFO slimp3 Auto-updater initialized
```

---

## Step 2: Create a Spotify Developer Account

1. **Go to Spotify Developer Dashboard:**
   - https://developer.spotify.com/dashboard

2. **Login or Create Account**
   - Use your personal Spotify account
   - Create a Spotify account if you don't have one

3. **Create an Application**
   - Click "Create an App"
   - Name it: "SlimP3" (or your preference)
   - Accept the terms
   - Click "Create"

4. **Get Your Credentials**
   - You'll see "Client ID" and "Client Secret"
   - **Client ID** - Copy this (looks like a long random string)
   - **Client Secret** - Click "Show" then copy this
   - **Keep these safe!** Don't share them

**Example:**
```
Client ID:     1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
Client Secret: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t
```

---

## Step 3: Install Spotify Support

### Option A: Automated Setup (Recommended)

```bash
bash ~/SlimP3/slimp3/spotify_setup.sh
```

The script will:
1. Install `spotipy` library
2. Create credentials directory
3. Prompt for your Spotify Client ID and Secret
4. Save credentials securely
5. Restart the service

**What the script does:**
```
[1/4] Installing spotipy library...
✓ spotipy installed successfully
[2/4] Checking for existing Spotify credentials...
✓ Found existing credentials
[3/4] Spotify credentials setup
  Enter your Spotify Client ID: [paste your ID]
  Enter your Spotify Client Secret: [paste your secret]
  ✓ Credentials saved to ~/.config/slimp3/spotify_creds.json
[4/4] Restarting SlimP3 service...
✓ Service restarted successfully
```

### Option B: Manual Setup

If you prefer manual setup:

```bash
# Install spotipy
pip install spotipy

# Create credentials file
mkdir -p ~/.config/slimp3
nano ~/.config/slimp3/spotify_creds.json
```

**File contents:**
```json
{
  "client_id": "your_client_id_here",
  "client_secret": "your_client_secret_here"
}
```

Save and exit (Ctrl+O, Enter, Ctrl+X in nano).

**Secure the file:**
```bash
chmod 600 ~/.config/slimp3/spotify_creds.json
```

**Restart service:**
```bash
systemctl --user restart slimp3
```

---

## Step 4: Verify Installation

Check if Spotify is working:

```bash
# View service logs
journalctl --user -u slimp3 -f
```

**Expected output:**
```
INFO slimp3 Spotify support enabled
INFO slimp3 Spotify auth configured
INFO slimp3 SpotifyApp initialized
```

**Test from your device:**
1. Press **MENU** on your 8BitDo controller
2. Use UP/DOWN to navigate to **Spotify**
3. If you see "Spotify" in the menu, installation is successful!

---

## Step 5: Use Spotify on SlimP3

### Basic Usage

**From Your Device:**
1. Press **MENU**
2. Navigate to **Spotify** (use UP/DOWN arrows)
3. Press **PLAY** to open Spotify app
4. Use UP/DOWN to scroll search results
5. Press **PLAY** to select a track

### From WiFi Dashboard (Future)

Once full web dashboard support is added, you'll be able to:
- Search for songs from your phone/computer
- Send results to the device
- Control playback remotely

---

## Step 6: Troubleshooting

### "Spotify not configured" on device

**Problem:** Spotify app shows "not configured"

**Solution:**
```bash
# Check if credentials file exists
ls -la ~/.config/slimp3/spotify_creds.json

# If file doesn't exist, re-run setup
bash ~/SlimP3/slimp3/spotify_setup.sh

# Check file permissions (should be 600)
ls -l ~/.config/slimp3/spotify_creds.json

# If wrong permissions, fix them
chmod 600 ~/.config/slimp3/spotify_creds.json

# Restart service
systemctl --user restart slimp3
```

### "spotipy not installed"

**Problem:** Service logs show "spotipy not installed - Spotify support disabled"

**Solution:**
```bash
# Install spotipy
pip install spotipy

# Restart service
systemctl --user restart slimp3
```

### "Connection failed" or "Search failed"

**Problem:** Spotify search returns errors

**Solution:**
```bash
# 1. Check internet connection
ping spotify.com

# 2. Verify credentials are correct
# Re-enter them:
bash ~/SlimP3/slimp3/spotify_setup.sh

# 3. Check service logs for details
journalctl --user -u slimp3 -f | grep -i spotify

# 4. Try a different search term
# Some searches may have no results
```

### "App doesn't appear in menu"

**Problem:** Spotify missing from menu list

**Solution:**
```bash
# 1. Check if latest code is pulled
cd ~/SlimP3
git status
git pull origin main

# 2. Verify menu.py includes Spotify
grep -i spotify slimp3/menu.py

# 3. Restart service
systemctl --user restart slimp3

# 4. Check logs for initialization errors
journalctl --user -u slimp3 -f
```

---

## Step 7: Verify Everything Works

### Quick Health Check

```bash
# 1. Check service status
systemctl --user status slimp3

# 2. Check recent logs
journalctl --user -u slimp3 -n 50

# 3. Test spotipy installation
python3 -c "import spotipy; print('spotipy OK')"

# 4. Check credentials file
cat ~/.config/slimp3/spotify_creds.json
```

**Expected output:**
```
Active: active (running)
Memory: 45.3M
...
spotipy OK
{
  "client_id": "1a2b3c...",
  "client_secret": "a1b2c3..."
}
```

### On-Device Testing

1. **Power on your SlimP3**
2. **Press MENU** → Select **Spotify**
3. If Spotify appears with options, it's working!
4. The display should show "No results yet" or similar

---

## Support & Documentation

### For More Information

- **User Guide:** See [SPOTIFY.md](SPOTIFY.md) for detailed features and usage
- **Setup Guide:** See [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md) for troubleshooting
- **Developer Info:** See [SPOTIFY_INTEGRATION_SUMMARY.md](SPOTIFY_INTEGRATION_SUMMARY.md) for technical details

### Common Questions

**Q: Do I need Spotify Premium?**
A: No, the lite version works with free accounts. Premium playback integration may come in a future update.

**Q: Does my Spotify account get used?**
A: No, only the developer credentials (Client ID/Secret) are used. Your personal Spotify account isn't accessed.

**Q: Can I search and play Spotify music directly?**
A: Search and browse work now. Direct playback integration is planned for a future update.

**Q: Is my credentials file secure?**
A: Yes, it's stored locally with 600 permissions (readable only by your user). Never commit it to Git.

**Q: What if I forgot my Client Secret?**
A: Go to your app page on the Spotify Developer Dashboard and regenerate it, then update your credentials file.

---

## Next Steps

After successful deployment:

1. **Explore Spotify Search**
   - Try searching for your favorite artists
   - Browse through results
   - See how the display updates

2. **Monitor Performance**
   - Check if search is fast enough
   - Note any display refresh issues
   - Report any bugs you find

3. **Provide Feedback**
   - What features would you like?
   - Is the interface intuitive?
   - Any performance issues?

4. **Future Updates**
   - Direct Spotify playback integration
   - Playlist browsing
   - Listening stats sync
   - And more!

---

## Success Indicators

After deployment, you should see:

✅ **Spotify appears in app menu**
✅ **No errors in service logs**
✅ **Search results display correctly**
✅ **Controller navigation works**
✅ **No "not configured" message**

---

## Deployment Timeline

| Step | Time | Action |
|------|------|--------|
| 1 | 2 min | Pull latest code |
| 2 | 3 min | Create Spotify developer account |
| 3 | 2 min | Run setup script or manual setup |
| 4 | 1 min | Verify installation |
| 5 | 2 min | Test on device |
| **Total** | **~10 minutes** | **Full deployment complete** |

---

## Need Help?

If you encounter issues:

1. **Check logs:**
   ```bash
   journalctl --user -u slimp3 -f
   ```

2. **Review troubleshooting section** above

3. **Re-run setup script:**
   ```bash
   bash ~/SlimP3/slimp3/spotify_setup.sh
   ```

4. **Check GitHub issues** for similar problems

---

## Congratulations! 🎉

Your SlimP3 now has Spotify integration!

**Enjoy browsing millions of songs directly from your pocket-sized music player!** 🎵

---

**Questions?** See [SPOTIFY.md](SPOTIFY.md) for detailed documentation.
**Found a bug?** Check the GitHub repository for issue tracking.
**Want to contribute?** See [SPOTIFY_INTEGRATION_SUMMARY.md](SPOTIFY_INTEGRATION_SUMMARY.md) for the roadmap.
