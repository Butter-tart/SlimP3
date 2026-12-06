#!/bin/bash
# Spotify setup script for SlimP3
# This script automates the installation and configuration of Spotify support

set -e

echo "================================"
echo "SlimP3 Spotify Setup"
echo "================================"
echo ""

# Check if running on Pi
if ! command -v systemctl &> /dev/null; then
    echo "Warning: systemctl not found. This script is designed for Raspberry Pi OS."
fi

# Step 1: Install spotipy
echo "[1/4] Installing spotipy library..."
if pip install spotipy 2>&1 | grep -q "Successfully installed"; then
    echo "✓ spotipy installed successfully"
else
    echo "✓ spotipy is up to date or was already installed"
fi
echo ""

# Step 2: Check for existing credentials
echo "[2/4] Checking for existing Spotify credentials..."
CREDS_FILE="$HOME/.config/slimp3/spotify_creds.json"
if [ -f "$CREDS_FILE" ]; then
    echo "✓ Found existing credentials at $CREDS_FILE"
    echo "  Skipping credential setup."
    SKIP_CREDS=1
else
    SKIP_CREDS=0
fi
echo ""

# Step 3: Credential setup
if [ $SKIP_CREDS -eq 0 ]; then
    echo "[3/4] Spotify credentials setup"
    echo "  You need a Spotify developer account to use this feature."
    echo "  Visit: https://developer.spotify.com/dashboard"
    echo ""
    echo "  Steps:"
    echo "    1. Login or create a Spotify account"
    echo "    2. Create a new application"
    echo "    3. Copy your Client ID"
    echo "    4. Copy your Client Secret"
    echo ""
    
    # Offer to use environment variables or file
    echo "  How would you like to configure credentials?"
    echo "    A) Store in ~/.config/slimp3/spotify_creds.json (recommended)"
    echo "    B) Use environment variables (manual setup)"
    echo ""
    read -p "  Choose (A/B): " choice
    
    if [[ "$choice" == "A" || "$choice" == "a" ]]; then
        mkdir -p ~/.config/slimp3
        
        read -p "  Enter your Spotify Client ID: " CLIENT_ID
        read -p "  Enter your Spotify Client Secret: " CLIENT_SECRET
        
        cat > "$CREDS_FILE" << EOF
{
  "client_id": "$CLIENT_ID",
  "client_secret": "$CLIENT_SECRET"
}
EOF
        chmod 600 "$CREDS_FILE"
        echo "  ✓ Credentials saved to $CREDS_FILE"
        
    elif [[ "$choice" == "B" || "$choice" == "b" ]]; then
        echo ""
        echo "  To use environment variables, run:"
        echo "    export SPOTIFY_CLIENT_ID='your_client_id'"
        echo "    export SPOTIFY_CLIENT_SECRET='your_client_secret'"
        echo "    systemctl --user restart slimp3"
        echo ""
        echo "  Or add to your shell profile (~/.bashrc or ~/.zshrc)"
    else
        echo "  Invalid choice. Skipping credentials setup."
        echo "  You can configure manually by editing $CREDS_FILE"
    fi
else
    echo "[3/4] Skipping credentials setup (already configured)"
fi
echo ""

# Step 4: Restart service
echo "[4/4] Restarting SlimP3 service..."
if command -v systemctl &> /dev/null; then
    if systemctl --user restart slimp3; then
        echo "✓ Service restarted successfully"
        echo ""
        echo "================================"
        echo "Setup Complete!"
        echo "================================"
        echo ""
        echo "Spotify app should now appear in your SlimP3 menu."
        echo ""
        echo "Usage:"
        echo "  1. Press MENU on your 8BitDo controller"
        echo "  2. Navigate to 'Spotify' (use UP/DOWN)"
        echo "  3. Press PLAY to open"
        echo "  4. Use UP/DOWN to browse results"
        echo "  5. Press PLAY to select a track"
        echo ""
        echo "To verify it's working:"
        echo "  journalctl --user -u slimp3 -f"
        echo ""
        echo "For help, see: SPOTIFY.md"
    else
        echo "⚠ Failed to restart service. Try:"
        echo "  systemctl --user restart slimp3"
    fi
else
    echo "⚠ systemctl not found. Please restart SlimP3 manually."
fi
