# Spotify on SlimP3 - Quick Start

## 30-Second Setup

```bash
bash ~/SlimP3/slimp3/spotify_setup.sh
```

The script will:
1. Install `spotipy`
2. Ask for your Spotify Client ID/Secret
3. Configure everything
4. Restart your device

**That's it!** 🎵

---

## Get Your Spotify Credentials (3 minutes)

1. Go to: https://developer.spotify.com/dashboard
2. Login or create Spotify account
3. Click "Create an App"
4. Accept terms and click "Create"
5. Copy the **Client ID**
6. Click "Show" next to **Client Secret** and copy it
7. Paste both into the setup script

**Example credentials:**
```
Client ID:     1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
Client Secret: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t
```

---

## Use Spotify on Your Device

1. Press **MENU**
2. Navigate to **Spotify** (use UP/DOWN arrows)
3. Press **PLAY**
4. Browse results with UP/DOWN
5. Press **PLAY** to select a track

---

## Verify It's Working

```bash
# Check status
systemctl --user status slimp3

# View logs
journalctl --user -u slimp3 -n 20

# See Spotify in menu on your device
```

**Expected to see:** "Spotify support enabled"

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Spotify not configured" | Re-run `bash ~/SlimP3/slimp3/spotify_setup.sh` |
| "spotipy not installed" | Run `pip install spotipy` then restart |
| "Connection failed" | Check WiFi connection and credentials |
| "No results" | Spotify app is working, that search just has no results |
| Spotify missing from menu | Pull latest code: `cd ~/SlimP3 && git pull origin main` |

---

## Common Questions

**Q: Do I need Spotify Premium?**
A: No, free accounts work fine!

**Q: Can I play songs directly?**
A: Search and browse work now. Direct playback coming soon!

**Q: Is this secure?**
A: Yes! Credentials stored locally, never shared.

**Q: What if I break something?**
A: Just run the setup script again. Music playback unaffected.

---

## Documentation

- **Full Setup Guide:** [SPOTIFY_DEPLOYMENT.md](SPOTIFY_DEPLOYMENT.md)
- **Features & Details:** [SPOTIFY.md](SPOTIFY.md)
- **Troubleshooting:** [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)

---

## Need Help?

```bash
# View logs (Ctrl+C to exit)
journalctl --user -u slimp3 -f

# Check everything
bash ~/SlimP3/slimp3/spotify_setup.sh

# Manual restart
systemctl --user restart slimp3
```

---

**You're all set! Start searching for music on Spotify from your SlimP3!** 🎵
