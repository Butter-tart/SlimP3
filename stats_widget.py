"""Stats widget for music screen display."""

def get_listening_stats_widget(companion_state):
    """
    Get a compact listening stats widget for the music screen.
    
    Returns:
        dict with stats_lines (list of strings) and emoji indicator
    """
    if not companion_state:
        return None
    
    try:
        env_data = companion_state.get_environment_data()
        
        # Compact widget format
        songs_today = env_data.get("session_songs", 0)
        streak = env_data.get("listening_streak", 0)
        mood = env_data.get("mood", "").title()
        
        # Create emoji indicator based on streak
        if streak >= 7:
            streak_indicator = "[7+]"
        elif streak >= 3:
            streak_indicator = "[3+]"
        elif streak >= 1:
            streak_indicator = "[1]"
        else:
            streak_indicator = "[ ]"
        
        # Create lines for widget
        lines = [
            "Songs: {} | {}".format(songs_today, streak_indicator),
            "Mood: {}".format(mood[:12]),  # Truncate to fit
        ]
        
        return {
            "stats_lines": lines,
            "songs_today": songs_today,
            "streak": streak,
            "mood": mood,
        }
    except Exception:
        return None


def render_stats_mini(stats_dict):
    """
    Render ultra-compact stats (single line).
    
    Returns:
        str: "5 songs | 7-day streak"
    """
    if not stats_dict:
        return None
    
    songs = stats_dict.get("songs_today", 0)
    streak = stats_dict.get("streak", 0)
    
    if streak > 0:
        return "{} songs | {}-day streak".format(songs, streak)
    else:
        return "{} songs today".format(songs)


__all__ = ["get_listening_stats_widget", "render_stats_mini"]
