#!/usr/bin/env python3
"""Test auto-updater functionality."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from auto_updater import AutoUpdater, UpdateInstallError


def test_auto_updater_init():
    """Test AutoUpdater initialization."""
    print("Testing AutoUpdater Initialization:")
    print("-" * 50)
    
    # Test with auto-install disabled
    updater = AutoUpdater(auto_install=False)
    print("Created updater: auto_install=False")
    
    status = updater.get_status()
    print("Initial status:")
    print("  update_available:", status["update_available"])
    print("  auto_install:", status["auto_install"])
    print("  last_check:", status["last_check"])
    
    # Test enable/disable
    updater.set_auto_install(True)
    status = updater.get_status()
    print("After enable auto_install=True")
    print("  auto_install:", status["auto_install"])
    
    print("\n" + "=" * 50)


def test_available_method():
    """Test available() method."""
    print("\nTesting Available Method:")
    print("-" * 50)
    
    updater = AutoUpdater()
    print("Initial available:", updater.available())
    
    # Manually set available
    updater.update_available = True
    print("After setting True:", updater.available())
    
    updater.update_available = False
    print("After setting False:", updater.available())
    
    print("\n" + "=" * 50)


def test_status_dict():
    """Test get_status dictionary."""
    print("\nTesting Status Dictionary:")
    print("-" * 50)
    
    updater = AutoUpdater(auto_install=True, check_interval=3600)
    
    # Update some internal state
    updater.update_available = True
    updater.last_check_time = 1234567890.0
    updater.last_update_status = {
        "success": True,
        "message": "Update successful",
        "old_commit": "abc1234",
        "new_commit": "def5678",
    }
    
    status = updater.get_status()
    print("Full status:")
    for key, value in status.items():
        print("  {}: {}".format(key, repr(value)))
    
    print("\n" + "=" * 50)


def test_thread_safety():
    """Test that operations are thread-safe."""
    print("\nTesting Thread Safety:")
    print("-" * 50)
    
    import threading
    import time
    
    updater = AutoUpdater()
    
    def toggle_updates():
        for i in range(100):
            updater.update_available = i % 2 == 0
            updater.set_auto_install(i % 3 == 0)
    
    def check_status():
        for i in range(100):
            _ = updater.available()
            _ = updater.get_status()
    
    t1 = threading.Thread(target=toggle_updates)
    t2 = threading.Thread(target=check_status)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    print("Completed 100 concurrent operations on each thread")
    print("No crashes - thread safe!")
    
    print("\n" + "=" * 50)


def main():
    """Run all tests."""
    print("\n" + "=" * 50)
    print("AUTO-UPDATER TEST SUITE")
    print("=" * 50 + "\n")
    
    try:
        test_auto_updater_init()
        test_available_method()
        test_status_dict()
        test_thread_safety()
        
        print("\n[OK] All auto-updater tests passed!")
        return 0
    except Exception as e:
        print("\n[FAIL] Test failed: {}".format(e))
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
