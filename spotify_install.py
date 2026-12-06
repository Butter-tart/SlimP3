#!/usr/bin/env python3
"""
SlimP3 Spotify Setup - Direct Python Version
This script sets up Spotify support without needing the bash script.
Run: python3 ~/SlimP3/spotify_install.py
"""

import os
import json
import sys
import subprocess

def run_command(cmd, description):
    """Run a command and return success status."""
    try:
        print(f"[*] {description}...")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"[✓] {description} - OK")
            return True
        else:
            print(f"[✗] {description} - FAILED")
            if result.stderr:
                print(f"    Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"[✗] {description} - ERROR: {e}")
        return False

def main():
    print("=" * 50)
    print("SlimP3 Spotify Setup")
    print("=" * 50)
    print()
    
    # Step 1: Install spotipy
    print("[Step 1/4] Installing spotipy library...")
    if not run_command("pip install spotipy", "Install spotipy"):
        print("Warning: spotipy installation may have failed, but continuing...")
    print()
    
    # Step 2: Check for existing credentials
    print("[Step 2/4] Checking for existing credentials...")
    creds_dir = os.path.expanduser("~/.config/slimp3")
    creds_file = os.path.join(creds_dir, "spotify_creds.json")
    
    if os.path.exists(creds_file):
        print(f"[✓] Found existing credentials at {creds_file}")
        response = input("Do you want to update them? (y/n): ").strip().lower()
        if response != 'y':
            print("Skipping credential setup")
            skip_creds = True
        else:
            skip_creds = False
    else:
        skip_creds = False
    print()
    
    # Step 3: Setup credentials
    if not skip_creds:
        print("[Step 3/4] Setting up Spotify credentials...")
        print()
        print("You need:")
        print("  1. Go to: https://developer.spotify.com/dashboard")
        print("  2. Login or create a Spotify account")
        print("  3. Create a new application")
        print("  4. Copy the Client ID and Client Secret")
        print()
        
        client_id = input("Enter your Spotify Client ID: ").strip()
        if not client_id:
            print("[✗] Client ID is required")
            return 1
        
        client_secret = input("Enter your Spotify Client Secret: ").strip()
        if not client_secret:
            print("[✗] Client Secret is required")
            return 1
        
        # Create directory
        os.makedirs(creds_dir, exist_ok=True)
        
        # Write credentials
        creds = {
            "client_id": client_id,
            "client_secret": client_secret
        }
        
        try:
            with open(creds_file, 'w') as f:
                json.dump(creds, f, indent=2)
            
            # Secure the file
            os.chmod(creds_file, 0o600)
            print(f"[✓] Credentials saved to {creds_file}")
            print(f"[✓] File permissions set to 600 (secure)")
        except Exception as e:
            print(f"[✗] Failed to save credentials: {e}")
            return 1
    else:
        print("[Step 3/4] Credentials setup - SKIPPED")
    print()
    
    # Step 4: Restart service
    print("[Step 4/4] Restarting SlimP3 service...")
    if run_command("systemctl --user restart slimp3", "Restart slimp3 service"):
        print()
        print("=" * 50)
        print("Setup Complete! ✓")
        print("=" * 50)
        print()
        print("Next steps:")
        print("  1. Check service status:")
        print("     systemctl --user status slimp3")
        print()
        print("  2. View logs:")
        print("     journalctl --user -u slimp3 -f")
        print()
        print("  3. On your device:")
        print("     - Press MENU on 8BitDo controller")
        print("     - You should see Spotify in the menu!")
        print()
        return 0
    else:
        print()
        print("Warning: Service restart may have failed.")
        print("Try manually: systemctl --user restart slimp3")
        return 1

if __name__ == "__main__":
    sys.exit(main())
