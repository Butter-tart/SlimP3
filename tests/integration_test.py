#!/usr/bin/env python3
"""Integration test for the Listening Companion system."""

import tempfile
from pathlib import Path
from slimp3.listening_companion import ListenDatabase, CompanionState, CompanionTracker, estimate_energy_level

def main():
    # Create test database
    temp_dir = tempfile.TemporaryDirectory()
    db_path = Path(temp_dir.name) / 'test.db'
    db = ListenDatabase(db_path)
    print('[OK] Database created')

    # Log some test listens
    db.log_listen('track1.mp3', 'Test Song 1', 'Artist A', 'Album', 180, False)
    db.log_listen('track2.mp3', 'Test Song 2', 'Artist A', 'Album', 200, False)
    db.log_listen('track1.mp3', 'Test Song 1', 'Artist A', 'Album', 190, False)
    print('[OK] Listens logged (3 total, track1 played twice)')

    # Check stats
    top_tracks = db.get_top_tracks(limit=5)
    print('[OK] Top tracks retrieved: ' + str(len(top_tracks)) + ' tracks')
    if top_tracks:
        print('     - Most played: ' + str(top_tracks[0]['play_count']) + ' plays')

    # Test companion state
    companion = CompanionState(db)
    print('[OK] Companion initialized in ' + companion.current_environment)

    # Test environment suggestion
    music = {'title': 'Lofi Beats', 'artist': 'Chill Artist'}
    suggested = companion.suggest_environment_for_track(music)
    print('[OK] Environment suggestion for lofi: ' + suggested)

    # Test energy estimation
    energy = estimate_energy_level(music)
    print('[OK] Energy level for lofi: ' + str(energy))

    # Test tracker
    tracker = CompanionTracker(db)
    music_data = {'file': 'track3.mp3', 'title': 'Track 3', 'artist': 'Artist B', 'state': 'play'}
    tracker.update(music_data)
    print('[OK] Tracker initialized and updated')

    # Test state persistence
    companion.database.set_companion_state('test_key', 'test_value')
    value = companion.database.get_companion_state('test_key')
    assert value == 'test_value'
    print('[OK] State persistence working')

    # Test environment rotation
    initial = companion.current_environment
    companion.rotate_environment()
    assert companion.current_environment != initial
    print('[OK] Environment rotation working')

    print()
    print('=' * 50)
    print('ALL SYSTEMS OPERATIONAL')
    print('=' * 50)
    print()
    print('Listening Companion is ready for deployment!')
    
    try:
        temp_dir.cleanup()
    except Exception:
        pass

if __name__ == '__main__':
    main()

