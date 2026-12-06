#!/usr/bin/env python3
"""Test stats widget functionality."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from stats_widget import get_listening_stats_widget, render_stats_mini


class MockCompanionState:
    """Mock companion state for testing."""
    
    def get_environment_data(self):
        return {
            "session_songs": 15,
            "listening_streak": 7,
            "mood": "energized",
            "emoji": "[S]",
            "title": "Studio",
            "description": "Music creation space",
        }


def test_listening_stats_widget():
    """Test stats widget generation."""
    print("Testing Listening Stats Widget:")
    print("-" * 50)
    
    companion = MockCompanionState()
    stats = get_listening_stats_widget(companion)
    
    print("Stats widget returned:")
    print("  Songs today:", stats['songs_today'])
    print("  Streak:", stats['streak'])
    print("  Mood:", stats['mood'])
    print("  Stats lines:")
    for line in stats['stats_lines']:
        print("    -", repr(line))
    
    print("\n" + "=" * 50)


def test_stats_mini():
    """Test compact stats rendering."""
    print("\nTesting Compact Stats Rendering:")
    print("-" * 50)
    
    # Test with streak
    stats_with_streak = {
        "songs_today": 15,
        "streak": 7,
        "mood": "energized"
    }
    result = render_stats_mini(stats_with_streak)
    print("With 7-day streak:", repr(result))
    
    # Test without streak
    stats_no_streak = {
        "songs_today": 3,
        "streak": 0,
        "mood": "calm"
    }
    result = render_stats_mini(stats_no_streak)
    print("No streak:", repr(result))
    
    # Test with high streak
    stats_high_streak = {
        "songs_today": 42,
        "streak": 21,
        "mood": "vibing"
    }
    result = render_stats_mini(stats_high_streak)
    print("With 21-day streak:", repr(result))
    
    print("\n" + "=" * 50)


def test_various_moods():
    """Test stats widget with various moods."""
    print("\nTesting Various Moods:")
    print("-" * 50)
    
    moods = ["calm", "moderate", "energized", "discovering", "introspective"]
    
    for mood in moods:
        class MockState:
            def get_environment_data(self):
                return {
                    "session_songs": 10,
                    "listening_streak": 5,
                    "mood": mood,
                }
        
        stats = get_listening_stats_widget(MockState())
        lines = stats['stats_lines']
        print("Mood '{}':".format(mood))
        for line in lines:
            print("  {}".format(repr(line)))
    
    print("\n" + "=" * 50)


def main():
    """Run all tests."""
    print("\n" + "=" * 50)
    print("LISTENING STATS WIDGET TEST SUITE")
    print("=" * 50 + "\n")
    
    try:
        test_listening_stats_widget()
        test_stats_mini()
        test_various_moods()
        
        print("\n[OK] All stats widget tests passed!")
        return 0
    except Exception as e:
        print("\n[FAIL] Test failed: {}".format(e))
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
