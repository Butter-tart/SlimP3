"""ASCII art character design for the Listening Companion."""

# Character name: VIBE - a musical entity that lives in different environments
# VIBE is a sound-reactive companion that evolves based on what you're listening to

# Base character states for different energy levels and environments
# Using ASCII-safe characters for Windows console compatibility
CHARACTER_POSES = {
    # Chill/Relaxed state (energy 0.0-0.3)
    "chill": [
        "  <-^->  ",
        "  *o*   ",
        "  ~~~  ",
    ],
    # Moderate state (energy 0.3-0.6)
    "moderate": [
        "  <-^->  ",
        "  *O*   ",
        "  ~~~  ",
    ],
    # Energetic state (energy 0.6-0.8)
    "energetic": [
        "  <-^->  ",
        "  *O*   ",
        "  ~ ~ ~",
    ],
    # Intense state (energy 0.8-1.0)
    "intense": [
        "  <-^->  ",
        "  <O>   ",
        " ~~ ~~",
    ],
}

# Environment-specific variations of the character
ENVIRONMENT_VARIANTS = {
    "record_shop": {
        "name": "VIBE",
        "setting": "Record Shop",
        "pose_prefix": "[R] ",
        "description": "Spinning through vinyl",
    },
    "downtown": {
        "name": "VIBE",
        "setting": "Downtown",
        "pose_prefix": "[C] ",
        "description": "Moving with the city rhythm",
    },
    "by_the_lake": {
        "name": "VIBE",
        "setting": "By the Lake",
        "pose_prefix": "[L] ",
        "description": "Floating peacefully",
    },
    "night_drive": {
        "name": "VIBE",
        "setting": "Night Drive",
        "pose_prefix": "[N] ",
        "description": "Cruising through the night",
    },
    "studio": {
        "name": "VIBE",
        "setting": "Studio",
        "pose_prefix": "[S] ",
        "description": "Creating the soundtrack",
    },
}

# Simple alternating animation frames for movement
ANIMATION_FRAMES = [
    [
        "  ◜◡◝  ",
        "  ♪ ♪  ",
        "  ~~~  ",
    ],
    [
        "  ◜◡◝  ",
        "  ♪ ♪  ",
        " ~~~ ~~",
    ],
]


def get_character_pose(energy_level, environment_key=None):
    """
    Get ASCII art pose based on music energy level.
    
    Args:
        energy_level: float 0.0-1.0
        environment_key: str (optional) for environment-specific styling
    
    Returns:
        list of str: ASCII art lines for the character
    """
    # Determine state based on energy
    if energy_level < 0.3:
        state = "chill"
    elif energy_level < 0.6:
        state = "moderate"
    elif energy_level < 0.8:
        state = "energetic"
    else:
        state = "intense"
    
    pose = CHARACTER_POSES.get(state, CHARACTER_POSES["moderate"])
    
    # Add environment prefix if specified
    if environment_key and environment_key in ENVIRONMENT_VARIANTS:
        variant = ENVIRONMENT_VARIANTS[environment_key]
        prefix = variant["pose_prefix"]
        # Add prefix to first line
        pose = [prefix + pose[0]] + pose[1:]
    
    return pose


def get_character_description(energy_level, environment_key=None):
    """Get text description of character state."""
    if energy_level < 0.3:
        mood = "calm and centered"
    elif energy_level < 0.6:
        mood = "grooving along"
    elif energy_level < 0.8:
        mood = "feeling the energy"
    else:
        mood = "totally vibing"
    
    if environment_key and environment_key in ENVIRONMENT_VARIANTS:
        setting = ENVIRONMENT_VARIANTS[environment_key]["setting"]
        return f"VIBE @ {setting} - {mood}"
    
    return f"VIBE - {mood}"


def render_character_screen(energy_level, environment_key, top_track=None):
    """
    Render a full character introduction screen.
    
    Returns:
        dict with screen data for display
    """
    pose = get_character_pose(energy_level, environment_key)
    
    # Build description
    if environment_key and environment_key in ENVIRONMENT_VARIANTS:
        variant = ENVIRONMENT_VARIANTS[environment_key]
        title = f"{variant['setting']}"
        desc = variant["description"]
    else:
        title = "Meet VIBE"
        desc = "Your Listening Companion"
    
    # Build lines for display
    lines = pose + ["", f"VIBE: {desc}"]
    
    if top_track:
        lines.append(f"Now: {top_track[:20]}")
    
    return {
        "screen": "info",
        "title": title,
        "lines": tuple(lines),
    }


def get_listening_reaction(stats):
    """
    Get VIBE's reaction to your listening stats.
    
    Args:
        stats: dict with keys like 'listens_today', 'streak', 'top_artist'
    
    Returns:
        str: reaction text
    """
    listens = stats.get("listens_today", 0)
    streak = stats.get("listening_streak", 0)
    
    if listens >= 50:
        return "VIBE: You're ON FIRE today! [fire]"
    elif listens >= 30:
        return "VIBE: What a listening session! [music]"
    elif listens >= 10:
        return "VIBE: Great vibes today! [star]"
    elif listens >= 1:
        return "VIBE: Starting the day right [headphones]"
    elif streak >= 7:
        return "VIBE: {}-day streak! Impressive [star]".format(streak)
    
    return "VIBE: Ready to listen [sound]"


def render_mini_character(energy_level, frame_index=0):
    """
    Render a small character indicator for the music screen.
    
    Args:
        energy_level: float 0.0-1.0
        frame_index: int for animation frame (0 or 1)
    
    Returns:
        str: single-line ASCII representation
    """
    if energy_level < 0.3:
        return "[*] <-^->  chill"
    elif energy_level < 0.6:
        return "[*] <-^->  grooving"
    elif energy_level < 0.8:
        return "[*] <-^->  vibing"
    else:
        return "[*] <-^->  intense"


__all__ = [
    "get_character_pose",
    "get_character_description",
    "render_character_screen",
    "get_listening_reaction",
    "render_mini_character",
    "ENVIRONMENT_VARIANTS",
]
