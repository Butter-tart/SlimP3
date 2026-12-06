# 📊 Listening Stats Widget

## What It Is

The **Listening Stats Widget** is a quick-glance display of your listening companion stats that appears on the **music screen** while you play music.

Instead of going to the Companion app to see your stats, they're now **instantly visible** while you listen!

---

## What You See

### On Your Music Screen

```
Now Playing: Song Title
Artist Name              [Vol]
[*] <-^->  grooving
VIBE @ Record Shop

5 songs | 7-day streak
Mood: Energized
```

The stats widget appears below the VIBE indicator and shows:
- **Songs today**: How many tracks you've listened to
- **Listening streak**: Days of consecutive listening
- **Current mood**: What VIBE is feeling right now

---

## Display Formats

### Full Widget (3 lines)
```
Now Playing: Awesome Track
Artist Name              [Vol: 75%]
[*] <-^->  vibing
VIBE @ Downtown

Songs: 15 | [7+]
Mood: Energized
```

### Compact Format (1 line)
```
5 songs | 7-day streak
```

Both are readable and non-intrusive on the e-paper display!

---

## Streak Indicators

The widget shows your streak with badges:

```
[ ]  - No streak (starting fresh)
[1]  - 1-day streak
[3+] - 3+ days (keep going!)
[7+] - 7+ days (amazing!)
```

---

## Updated in Real-Time

The widget updates:
- ✓ When a song finishes (play counter increases)
- ✓ When mood changes (music energy shifts)
- ✓ When streak updates (at midnight)
- ✓ Every 2 seconds (along with music data refresh)

No need to open the Companion app to see your progress!

---

## Examples by Listening Session

### Morning (New Day)
```
3 songs | [ ]
Mood: Discovering
```
*Just started your listening journey today*

### Afternoon (Building Session)
```
18 songs | [7+]
Mood: Energized
```
*You're on a roll! Maintaining your 7-day streak*

### Evening (Full Session)
```
35 songs | [7+]
Mood: Moderate
```
*Great listening day! Celebrating your dedication*

### Late Night (Winding Down)
```
42 songs | [7+]
Mood: Introspective
```
*Listening journey nearly complete for the day*

---

## How It Works

The stats come from your **Listening Companion database**:

1. **Songs today**: Counts unique listens since midnight
2. **Listening streak**: Days of consecutive listening (auto-tracked)
3. **Mood**: Current mood based on music energy level

All data is stored locally—no internet, no tracking!

---

## Integration

The stats widget is automatically integrated:
- ✓ Menu.py handles display on music screen
- ✓ Stats_widget.py generates the data
- ✓ Companion database provides the numbers
- ✓ No additional setup required!

---

## Privacy

✓ All stats are **local only**
✓ Data stored in device SQLite database
✓ No cloud sync or tracking
✓ Your listening is entirely private

---

## Upcoming Features

Possible future enhancements:
- Swipe to toggle stats visibility
- Different stats themes
- Historical stats graphs
- Export stats to file

For now, enjoy your stats at a glance! 📊🎵
