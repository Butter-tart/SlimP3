import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from slimp3.updates import UpdateCheckError, UpdateChecker, check_for_updates


class GitUpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.remote = self.root / "remote.git"
        self.writer = self.root / "writer"
        self.clone = self.root / "clone"
        env = patch.dict(os.environ, {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
        env.start()
        self.addCleanup(env.stop)
        self.git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.git(self.root, "clone", str(self.remote), str(self.writer))
        self.configure(self.writer)
        self.commit(self.writer, "first")
        self.git(self.writer, "push", "-u", "origin", "main")
        self.git(self.root, "clone", str(self.remote), str(self.clone))
        self.configure(self.clone)

    def git(self, directory, *args):
        return subprocess.run(
            ["git", "-C", str(directory), *args], check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        ).stdout.strip()

    def configure(self, directory):
        self.git(directory, "config", "user.name", "SlimP3 Test")
        self.git(directory, "config", "user.email", "test@example.invalid")

    def commit(self, directory, name):
        (directory / f"{name}.txt").write_text(name, encoding="utf-8")
        self.git(directory, "add", f"{name}.txt")
        self.git(
            directory, "commit", "-m", name, "-m",
            "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>",
        )

    def test_up_to_date_ahead_remote_and_working_tree_preserved(self):
        self.assertFalse(check_for_updates(self.clone))
        self.commit(self.writer, "remote")
        self.git(self.writer, "push")
        (self.clone / "local-note.txt").write_text("unchanged", encoding="utf-8")
        head = self.git(self.clone, "rev-parse", "HEAD")
        self.assertTrue(check_for_updates(self.clone))
        self.assertEqual(self.git(self.clone, "rev-parse", "HEAD"), head)
        self.assertEqual((self.clone / "local-note.txt").read_text(), "unchanged")
        self.git(self.clone, "pull", "--ff-only")
        self.assertFalse(check_for_updates(self.clone))
        self.commit(self.clone, "local")
        self.assertFalse(check_for_updates(self.clone))

    def test_diverged_history_and_offline_remote(self):
        self.commit(self.clone, "local")
        self.commit(self.writer, "remote")
        self.git(self.writer, "push")
        self.assertTrue(check_for_updates(self.clone))
        self.git(self.clone, "remote", "set-url", "origin", str(self.root / "missing.git"))
        with self.assertRaises(UpdateCheckError):
            check_for_updates(self.clone)

    def test_detached_head_and_missing_upstream_report_errors(self):
        self.git(self.clone, "checkout", "--detach")
        with self.assertRaises(UpdateCheckError):
            check_for_updates(self.clone)
        self.git(self.clone, "checkout", "main")
        self.git(self.clone, "branch", "--unset-upstream")
        with self.assertRaises(UpdateCheckError):
            check_for_updates(self.clone)

    def test_shallow_clone_reports_unsupported_history(self):
        self.commit(self.writer, "second")
        self.git(self.writer, "push")
        shallow = self.root / "shallow"
        self.git(self.root, "clone", "--depth=1", self.remote.as_uri(), str(shallow))
        with self.assertRaisesRegex(UpdateCheckError, "full Git clone"):
            check_for_updates(shallow)


class CheckerTests(unittest.TestCase):
    def test_failure_retains_last_result_and_retries_sooner(self):
        checker = UpdateChecker()
        checker._available = True
        delays = []

        def wait(delay):
            delays.append(delay)
            if len(delays) == 1:
                self.assertTrue(checker.available())
            else:
                raise StopIteration

        with patch("slimp3.updates.check_for_updates", side_effect=[UpdateCheckError("offline"), False]):
            with patch("slimp3.updates.threading.Event") as event:
                event.return_value.wait.side_effect = wait
                with self.assertLogs("slimp3.updates", level="WARNING"):
                    with self.assertRaises(StopIteration):
                        checker.run()
        self.assertEqual(delays, [600, 21600])
        self.assertFalse(checker.available())


if __name__ == "__main__":
    unittest.main()
