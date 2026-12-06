#!/usr/bin/env python3
"""Test VIBE character design integration."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from companion_character import (
    get_character_pose,
    get_character_description,
    render_character_screen,
    get_listening_reaction,
    render_mini_character,
)

def test_character_poses():
    """Test all energy levels produce different poses."""
    print("Testing VIBE Poses:")
    print("-" * 50)
    
    energy_levels = [0.1, 0.4, 0.7, 0.95]
    energy_names = ["Chill", "Moderate", "Energetic", "Intense"]
    
    for energy, name in zip(energy_levels, energy_names):
        pose = get_character_pose(energy)
        print("\n{} (Energy: {}):".format(name, energy))
        for line in pose:
            print(repr(line))
    
    print("\n" + "=" * 50)

def test_environment_variants():
    """Test VIBE in different environments."""
    print("\nTesting VIBE in Different Environments:")
    print("-" * 50)
    
    environments = ["record_shop", "downtown", "by_the_lake", "night_drive", "studio"]
    
    for env in environments:
        pose = get_character_pose(0.5, env)
        desc = get_character_description(0.5, env)
        print("\n{}:".format(desc))
        for line in pose:
            print(repr(line))
    
    print("\n" + "=" * 50)

def test_mini_character():
    """Test mini character for music screen."""
    print("\nTesting Mini VIBE (Music Screen):")
    print("-" * 50)
    
    energy_levels = [0.1, 0.4, 0.7, 0.95]
    for energy in energy_levels:
        mini = render_mini_character(energy)
        print("Energy {}: {}".format(energy, repr(mini)))
    
    print("\n" + "=" * 50)

def test_reactions():
    """Test VIBE reactions to listening stats."""
    print("\nTesting VIBE Reactions:")
    print("-" * 50)
    
    test_cases = [
        {"listens_today": 2, "streak": 0},
        {"listens_today": 15, "streak": 0},
        {"listens_today": 35, "streak": 0},
        {"listens_today": 55, "streak": 0},
        {"listens_today": 0, "streak": 7},
    ]
    
    for stats in test_cases:
        reaction = get_listening_reaction(stats)
        print("{}: {}".format(stats, repr(reaction)))
    
    print("\n" + "=" * 50)

def test_character_screen():
    """Test full character screen rendering."""
    print("\nTesting Character Screen:")
    print("-" * 50)
    
    screen = render_character_screen(0.7, "downtown", "Awesome Song - Cool Artist")
    print("Title: {}".format(screen['title']))
    print("Screen: {}".format(screen['screen']))
    print("Lines:")
    for line in screen['lines']:
        print("  {}".format(repr(line)))
    
    print("\n" + "=" * 50)

def main():
    """Run all character tests."""
    print("\n" + "=" * 50)
    print("VIBE CHARACTER DESIGN TEST SUITE")
    print("=" * 50 + "\n")
    
    try:
        test_character_poses()
        test_environment_variants()
        test_mini_character()
        test_reactions()
        test_character_screen()
        
        print("\n[OK] All character tests completed successfully!")
        return 0
    except Exception as e:
        print("\n[FAIL] Test failed: {}".format(e))
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())

