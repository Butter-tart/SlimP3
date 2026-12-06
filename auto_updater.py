"""Automatic update checker and installer for SlimP3."""

import logging
import os
import subprocess
import threading
import time
from pathlib import Path

LOG = logging.getLogger(__name__)
PROJECT = Path(__file__).resolve().parent


class UpdateInstallError(Exception):
    """Raised when installation fails."""
    pass


def git(project, *args, allowed=(0,)):
    """Run git command safely."""
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_SSH_COMMAND"] = "ssh -o BatchMode=yes"
    try:
        result = subprocess.run(
            ["git", "-C", str(project), *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30,
            env=env,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise UpdateInstallError("Git command failed: {}".format(exc))
    if result.returncode not in allowed:
        raise UpdateInstallError(
            "Git {} failed: {}".format(
                " ".join(args), result.stderr.strip() or "unknown error"
            )
        )
    return result


def check_for_updates(project=PROJECT):
    """Check if updates are available."""
    try:
        root = Path(git(project, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
        if root != Path(project).resolve():
            raise UpdateInstallError("Not at Git root")
        
        if git(project, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
            raise UpdateInstallError("Shallow clone not supported")
        
        branch = git(project, "symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
        remote = git(project, "config", "--get", "branch.{}.remote".format(branch)).stdout.strip()
        ref = git(project, "config", "--get", "branch.{}.merge".format(branch)).stdout.strip()
        
        if not remote or not ref.startswith("refs/heads/"):
            raise UpdateInstallError("No tracking branch configured")
        
        response = git(project, "ls-remote", "--exit-code", "--heads", remote, ref).stdout.strip()
        parts = response.split()
        
        if len(parts) != 2 or parts[1] != ref:
            raise UpdateInstallError("Invalid remote response")
        
        revision = parts[0]
        local = git(project, "rev-parse", "HEAD").stdout.strip()
        
        return local != revision, revision, local
    except UpdateInstallError as exc:
        LOG.warning("Update check failed: %s", exc)
        return False, None, None


def install_update(project=PROJECT, restart_service=True):
    """
    Install available updates and optionally restart service.
    
    Args:
        project: Path to SlimP3 project
        restart_service: Whether to restart slimp3 service after update
    
    Returns:
        dict: Status with keys: success, message, old_commit, new_commit
    """
    result = {
        "success": False,
        "message": "",
        "old_commit": None,
        "new_commit": None,
    }
    
    try:
        # Get current commit
        result["old_commit"] = git(project, "rev-parse", "HEAD").stdout.strip()[:7]
        
        # Fetch latest
        LOG.info("Fetching latest updates...")
        git(project, "fetch", "--no-tags", "--no-write-fetch-head", "origin", "HEAD")
        
        # Pull with fast-forward only
        LOG.info("Pulling updates...")
        git(project, "pull", "--ff-only", "origin", "HEAD")
        
        # Get new commit
        result["new_commit"] = git(project, "rev-parse", "HEAD").stdout.strip()[:7]
        
        # Restart service if requested
        if restart_service:
            LOG.info("Restarting SlimP3 service...")
            restart_result = subprocess.run(
                ["systemctl", "--user", "restart", "slimp3"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if restart_result.returncode != 0:
                raise UpdateInstallError("Service restart failed: {}".format(
                    restart_result.stderr.strip()
                ))
            LOG.info("Service restarted")
        
        result["success"] = True
        result["message"] = "Updated from {} to {}".format(
            result["old_commit"], result["new_commit"]
        )
        LOG.info("Update successful: %s", result["message"])
        
    except UpdateInstallError as exc:
        result["message"] = "Update failed: {}".format(str(exc))
        LOG.error("Update installation failed: %s", exc)
    except Exception as exc:
        result["message"] = "Unexpected error: {}".format(str(exc))
        LOG.error("Unexpected error during update: %s", exc)
    
    return result


class AutoUpdater:
    """Background auto-updater service."""
    
    def __init__(self, auto_install=False, check_interval=6*60*60):
        """
        Initialize auto-updater.
        
        Args:
            auto_install: If True, automatically install updates
            check_interval: Seconds between checks (default: 6 hours)
        """
        self.auto_install = auto_install
        self.check_interval = check_interval
        self.update_available = False
        self.last_check_time = None
        self.last_update_status = None
        self._lock = threading.Lock()
    
    def available(self):
        """Check if update is available."""
        with self._lock:
            return self.update_available
    
    def set_auto_install(self, enabled):
        """Enable/disable auto-installation."""
        with self._lock:
            self.auto_install = enabled
            LOG.info("Auto-install: %s", "enabled" if enabled else "disabled")
    
    def get_status(self):
        """Get last update check status."""
        with self._lock:
            return {
                "update_available": self.update_available,
                "last_check": self.last_check_time,
                "last_status": self.last_update_status,
                "auto_install": self.auto_install,
            }
    
    def run(self):
        """Background update check loop."""
        while True:
            try:
                update_available, remote_commit, local_commit = check_for_updates()
                
                with self._lock:
                    self.update_available = update_available
                    self.last_check_time = time.time()
                    
                    if update_available:
                        LOG.info("Update available: %s -> %s", local_commit[:7], remote_commit[:7])
                        
                        if self.auto_install:
                            LOG.info("Auto-installing update...")
                            status = install_update(restart_service=True)
                            self.last_update_status = status
                            if status["success"]:
                                self.update_available = False
                                LOG.info("Auto-update successful")
                            else:
                                LOG.warning("Auto-update failed: %s", status["message"])
                    else:
                        LOG.debug("No updates available")
                
                delay = self.check_interval
            
            except Exception as exc:
                LOG.warning("Update check error: %s", exc)
                delay = 10 * 60  # Retry in 10 minutes
            
            threading.Event().wait(delay)


__all__ = [
    "check_for_updates",
    "install_update",
    "AutoUpdater",
    "UpdateInstallError",
]
