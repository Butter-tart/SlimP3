# QUICK FIX FOR SPOTIFY SETUP ERROR

If you're getting "No such file or directory" error, try these solutions in order:

## Solution 1: Fix File Permissions (Most Likely Issue)

```bash
cd ~/SlimP3
chmod +x slimp3/spotify_setup.sh
bash slimp3/spotify_setup.sh
```

The script needs execute permissions!

## Solution 2: Use Alternative Path

If you're in the SlimP3 directory:

```bash
bash ./slimp3/spotify_setup.sh
```

Or if you're in the slimp3 directory:

```bash
cd ~/SlimP3/slimp3
bash spotify_setup.sh
```

## Solution 3: Use Full Path

```bash
bash ~/SlimP3/slimp3/spotify_setup.sh
```

## Solution 4: Run Python Setup Directly

If the bash script still has issues, run this Python setup instead:

```bash
cd ~/SlimP3
python3 << 'EOF'
import os
import json
import subprocess

print("================================")
print("SlimP3 Spotify Setup")
print("================================")
print()

# Install spotipy
print("[1/4] Installing spotipy library...")
subprocess.run(['pip', 'install', 'spotipy'], capture_output=True)
print("✓ spotipy installed")
print()

# Check credentials
print("[2/4] Checking for existing credentials...")
creds_file = os.path.expanduser("~/.config/slimp3/spotify_creds.json")
if os.path.exists(creds_file):
    print("✓ Found existing credentials")
else:
    print("[3/4] Setting up credentials...")
    
    client_id = input("Enter your Spotify Client ID: ")
    client_secret = input("Enter your Spotify Client Secret: ")
    
    os.makedirs(os.path.dirname(creds_file), exist_ok=True)
    
    creds = {
        "client_id": client_id,
        "client_secret": client_secret
    }
    
    with open(creds_file, 'w') as f:
        json.dump(creds, f)
    
    os.chmod(creds_file, 0o600)
    print(f"✓ Credentials saved to {creds_file}")

print()
print("[4/4] Restarting SlimP3 service...")
result = subprocess.run(['systemctl', '--user', 'restart', 'slimp3'])

if result.returncode == 0:
    print("✓ Service restarted successfully")
    print()
    print("================================")
    print("Setup Complete!")
    print("================================")
else:
    print("⚠ Service restart had an issue")

EOF
```

## Which Solution to Use?

| Situation | Use |
|-----------|-----|
| **Most Common** | Solution 1 (fix permissions) |
| **In slimp3 directory** | Solution 2 |
| **Full path not working** | Solution 3 |
| **Script still fails** | Solution 4 (Python) |

## Step-by-Step Instructions

### For Solution 1 (Recommended):

```bash
# Step 1: Go to SlimP3 directory
cd ~/SlimP3

# Step 2: Check if script exists
ls -la slimp3/spotify_setup.sh

# Step 3: Make it executable
chmod +x slimp3/spotify_setup.sh

# Step 4: Run it
bash slimp3/spotify_setup.sh
```

### For Solution 4 (If Script Fails):

```bash
# Just paste the Python setup code from Solution 4 above
# Or save it as a file and run it
```

## Verification

After running setup, verify:

```bash
# Check service status
systemctl --user status slimp3

# Check logs
journalctl --user -u slimp3 -n 20

# Check credentials exist
ls -la ~/.config/slimp3/spotify_creds.json

# See Spotify in menu
# Press MENU on 8BitDo controller!
```

## Still Having Issues?

If none of these work, let me know:
1. What's the exact error message you see?
2. What directory are you in when you run the command?
3. Does `ls slimp3/spotify_setup.sh` show the file exists?

You can also manually configure Spotify without the script:

```bash
# 1. Install spotipy
pip install spotipy

# 2. Create credentials directory
mkdir -p ~/.config/slimp3

# 3. Create credentials file
nano ~/.config/slimp3/spotify_creds.json

# 4. Paste this and add your credentials:
# {
#   "client_id": "your_id_here",
#   "client_secret": "your_secret_here"
# }

# 5. Save file (Ctrl+O, Enter, Ctrl+X in nano)

# 6. Secure it
chmod 600 ~/.config/slimp3/spotify_creds.json

# 7. Restart service
systemctl --user restart slimp3
```

---

**Most likely fix:** Run `chmod +x slimp3/spotify_setup.sh` first, then run the script.

Let me know if you need help!
