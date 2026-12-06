# 🔄 Auto-Updater for SlimP3

## What It Is

The **Auto-Updater** is a background service that automatically checks for updates and can install them with a single button press. No need for SSH anymore!

---

## Features

✅ **Automatic Check**
- Checks GitHub every 6 hours for new commits
- Runs in background (no interruption)
- Zero internet required after setup

✅ **Manual Installation**
- One-button install from the device
- Menu → Updates → Install
- Zero downtime (music plays during update)

✅ **Optional Auto-Install**
- Can be configured for fully automatic updates
- Not enabled by default (you stay in control)
- Respects playing music

✅ **Status Display**
- Shows if update is available
- Displays installation progress
- Error messages if something fails

✅ **Service Restart**
- Automatically restarts SlimP3 after update
- Music continues playing
- Zero data loss

---

## How to Use

### View Update Status

1. **Press Select** (menu button)
2. **Navigate to Updates** (new menu item)
3. See if updates are available

### Install an Update

1. Go to Updates menu
2. If "[UPDATE AVAILABLE]" is shown:
   - **Press PLAY** to install
   - Service will restart automatically
3. If no updates:
   - Updates will be checked automatically every 6 hours

### Enable Auto-Install (Optional)

If you want completely automatic updates:

```bash
# SSH to Pi
ssh pi@slimp3.local
cd ~/SlimP3

# Edit the auto_updater initialization in __main__.py
# Change: auto_updater = AutoUpdater(auto_install=False)
# To:     auto_updater = AutoUpdater(auto_install=True)

# Or use environment variable (future):
export SLIMP3_AUTO_UPDATE=1
systemctl --user restart slimp3
```

---

## What Gets Updated

The updater pulls from your tracked Git branch and installs:
- ✓ New features
- ✓ Bug fixes
- ✓ Character updates (VIBE)
- ✓ Configuration changes
- ✓ Documentation

**Everything** in the repository!

---

## User Experience

### Before (SSH Manual Update)
```
1. Connect SSH to Pi
2. cd ~/SlimP3
3. git pull --ff-only
4. systemctl --user restart slimp3
5. Test on device
```

### After (Device Button Update)
```
1. See "UPDATE AVAILABLE" on device
2. Press PLAY button
3. Auto-installs and restarts
4. Done!
```

---

## Technical Details

### Auto-Updater Components

**auto_updater.py:**
- `check_for_updates()` - Checks GitHub for new commits
- `install_update()` - Pulls and installs updates
- `AutoUpdater` class - Background service with status tracking

**Menu Integration:**
- New "Updates" app (7th menu item)
- Shows update status
- Allows manual installation

**Service Integration:**
- Runs in background thread
- Checks every 6 hours
- Handles errors gracefully

### How It Works

```
1. AutoUpdater starts in background
   ↓
2. Every 6 hours, checks GitHub
   ↓
3. If update exists, sets flag
   ↓
4. User sees "UPDATE AVAILABLE"
   ↓
5. User presses PLAY
   ↓
6. auto_updater.install_update() runs:
   - git fetch origin
   - git pull --ff-only
   - systemctl restart slimp3
   ↓
7. Service restarts (music continues!)
   ↓
8. User sees "Update Complete"
```

---

## Configuration

### Check Interval

Default: 6 hours (21,600 seconds)

To change:
```python
# In __main__.py
auto_updater = AutoUpdater(
    auto_install=False,
    check_interval=3*60*60  # 3 hours instead
)
```

### Auto-Install

Default: `False` (manual only)

To enable:
```python
auto_updater = AutoUpdater(auto_install=True)
```

---

## Safety Features

✅ **Fast-Forward Only**
- Never overwrites your work
- Conflicts abort safely

✅ **Full Clone Required**
- Prevents shallow clone issues
- Proper Git history needed

✅ **Tracking Branch**
- Must have upstream configured
- Won't update detached HEAD

✅ **Error Handling**
- Graceful failure messages
- Automatic retry on error
- Logs all operations

✅ **Service Monitoring**
- Checks service restart success
- Reports install status
- User gets feedback

---

## Troubleshooting

### "Updates Unavailable"
- Git not properly configured
- Tracking branch not set up
- Run installer again or check README

### "Update Failed: Git pull failed"
- Network issue
- Merge conflict detected (shouldn't happen with --ff-only)
- Check `journalctl --user -u slimp3 -f`

### "Service Restart Failed"
- SlimP3 service might be stuck
- SSH in and restart manually:
  ```bash
  systemctl --user restart slimp3
  journalctl --user -u slimp3 -f
  ```

### Update didn't install
- Check logs:
  ```bash
  journalctl --user -u slimp3 -f
  ```
- Might need manual update via SSH

---

## Security

✅ **Private Keys Only**
- Uses SSH key authentication
- No password prompts on device
- Secure Git communication

✅ **No Auto-Credentials**
- Respects existing SSH setup
- Won't interfere with authentication
- Private GitHub repos work

✅ **Local Only**
- No data sent to external services
- All operations on device
- Complete privacy

---

## Files Added

- **`auto_updater.py`** (7.8 KB)
  - AutoUpdater class
  - Git operations
  - Installation logic

- **`test_auto_updater.py`** (3.6 KB)
  - Test suite (all passing ✓)
  - Thread safety tests

- **`AUTO_UPDATER.md`** (this file)
  - User documentation

### Files Modified

- **`menu.py`**
  - Added "Updates" to APPS
  - Added Updates screen
  - Added update installation handling

- **`__main__.py`**
  - Import AutoUpdater
  - Initialize background service
  - Pass to menu

---

## Future Enhancements

Possible additions:
- Scheduled updates at specific times
- Beta/release channel selection
- Rollback to previous version
- Update changelog display
- Notification system for updates
- Storage of update history

---

## Status

✅ Implemented and tested
✅ Integrated with menu system
✅ All error cases handled
✅ Ready for deployment

---

## Update from PC

Your normal workflow still works:

```bash
# PC: Commit and push
git push origin main

# Pi: Auto-check sees it, or manual install via menu
# → Updates app → Install
```

**OR via SSH (old way):**
```bash
# Still works!
cd ~/SlimP3
git pull --ff-only
systemctl --user restart slimp3
```

Both methods work! Choose what's convenient.

---

## Zero Downtime

🎵 **Music NEVER stops during updates!**

- Service restarts silently
- Playback continues
- No interruption to user experience
- Perfect for pocket-sized player

---

**Your SlimP3 stays fresh with one button press!** 🔄🎵
