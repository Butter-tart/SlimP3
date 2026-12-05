"""Check the tracked Git branch without changing the working tree."""

import logging
import os
from pathlib import Path
import subprocess
import threading

LOG = logging.getLogger(__name__)
PROJECT = Path(__file__).resolve().parent
CHECK_INTERVAL = 6 * 60 * 60
RETRY_INTERVAL = 10 * 60


class UpdateCheckError(Exception):
    pass


def git(project, *args, allowed=(0,)):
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
        raise UpdateCheckError(f"Git update check failed: {exc}") from exc
    if result.returncode not in allowed:
        raise UpdateCheckError(
            f"Git {' '.join(args)} failed: {result.stderr.strip() or 'unknown error'}"
        )
    return result


def check_for_updates(project=PROJECT):
    root = Path(git(project, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    if root != Path(project).resolve():
        raise UpdateCheckError("SlimP3 is not installed at the root of a Git checkout")
    if git(project, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        raise UpdateCheckError("A full Git clone is required to compare update history")
    branch = git(project, "symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
    remote = git(project, "config", "--get", f"branch.{branch}.remote").stdout.strip()
    ref = git(project, "config", "--get", f"branch.{branch}.merge").stdout.strip()
    if not remote or remote == "." or not ref.startswith("refs/heads/"):
        raise UpdateCheckError("The current branch must track a remote branch")

    response = git(project, "ls-remote", "--exit-code", "--heads", remote, ref).stdout.strip()
    parts = response.split()
    if len(parts) != 2 or parts[1] != ref or len(parts[0]) not in (40, 64):
        raise UpdateCheckError("Remote returned an invalid branch reference")
    revision = parts[0]
    if any(char not in "0123456789abcdefABCDEF" for char in revision):
        raise UpdateCheckError("Remote returned an invalid commit ID")
    local = git(project, "rev-parse", "HEAD").stdout.strip()
    if local == revision:
        return False

    git(project, "fetch", "--no-tags", "--no-write-fetch-head", remote, ref)
    if git(project, "cat-file", "-e", revision + "^{commit}", allowed=(0, 1, 128)).returncode:
        raise UpdateCheckError("Remote branch changed during the check; will retry")
    return git(project, "merge-base", "--is-ancestor", revision, "HEAD", allowed=(0, 1)).returncode == 1


class UpdateChecker:
    def __init__(self):
        self._available = False
        self._lock = threading.Lock()

    def available(self):
        with self._lock:
            return self._available

    def run(self):
        while True:
            try:
                available = check_for_updates()
            except UpdateCheckError as exc:
                LOG.warning("Update check unavailable: %s", exc)
                delay = RETRY_INTERVAL
            else:
                with self._lock:
                    self._available = available
                LOG.info("SlimP3 update %s", "available" if available else "not available")
                delay = CHECK_INTERVAL
            threading.Event().wait(delay)
