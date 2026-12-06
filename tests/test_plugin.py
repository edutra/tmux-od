#!/usr/bin/env python3
"""Exercise the plugin against an isolated tmux server."""
import json
import os
from pathlib import Path
import pty
import shlex
import subprocess
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PluginTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tmux-od-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.socket = str(self.base / "socket")
        self.env = dict(os.environ, TMUX="")
        self.tmux("-f", "/dev/null", "new-session", "-d", "-s", "test",
                  "-c", str(self.base))
        self.addCleanup(lambda: self.tmux("kill-server", check=False))
        pid = self.tmux("display-message", "-p", "#{pid}").stdout.strip()
        self.env["TMUX"] = f"{self.socket},{pid},0"
        self.log = self.base / "arguments.json"
        self.env["OD_TEST_LOG"] = str(self.log)
        self.mock = self.base / "mock explorer"
        self.mock.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "from pathlib import Path\n"
            "Path(os.environ['OD_TEST_LOG']).write_text(json.dumps(sys.argv[1:]))\n"
        )
        self.mock.chmod(0o755)
        # run-shell inherits the server environment, so set the test log there too.
        self.tmux("set-environment", "-g", "OD_TEST_LOG", str(self.log))
        self.tmux("set-option", "-g", "@od-explorer", str(self.mock))
        subprocess.run(["bash", str(ROOT / "od.tmux")], env=self.env, check=True)

    def tmux(self, *args, check=True):
        return subprocess.run(["tmux", "-S", self.socket, *args],
                              env=self.env, text=True, capture_output=True,
                              check=check)

    def open_current_directory(self):
        binding = self.tmux("list-keys", "-T", "tmux-od", "d").stdout
        parts = shlex.split(binding)
        command = parts[parts.index("run-shell") + 2]
        self.tmux("run-shell", "-t", "test:", command)

    def test_bindings_and_reload(self):
        subprocess.run(["bash", str(ROOT / "od.tmux")], env=self.env, check=True)
        bindings = self.tmux("list-keys", "-T", "tmux-od").stdout
        self.assertEqual(len(bindings.splitlines()), 4)
        self.assertIn("select-pane -t :.+", bindings)
        self.assertEqual(bindings.count("switch-client -T root"), 2)
        self.assertIn("switch-client -T tmux-od",
                      self.tmux("list-keys", "-T", "prefix", "o").stdout)
        self.assertIn("select-layout -E",
                      self.tmux("list-keys", "-T", "prefix", "E").stdout)

    def test_current_path_and_shell_characters(self):
        for name in ["first", "space ' quote \" $HOME ; # hash $(touch INJECTED)"]:
            with self.subTest(name=name):
                directory = self.base / name
                directory.mkdir()
                self.tmux("new-window", "-t", "test:", "-c", str(directory))
                self.open_current_directory()
                self.assertEqual(json.loads(self.log.read_text()),
                                 ["--", str(directory)])
        self.assertFalse((self.base / "INJECTED").exists())

    def test_default_explorer(self):
        (self.base / "thunar").symlink_to(self.mock)
        self.env["PATH"] = str(self.base) + os.pathsep + self.env["PATH"]
        for value in [None, ""]:
            if value is None:
                self.tmux("set-option", "-gu", "@od-explorer")
            else:
                self.tmux("set-option", "-g", "@od-explorer", value)
            subprocess.run([str(ROOT / "scripts/open-directory.sh"), str(self.base)],
                           env=self.env, check=True)
            self.assertEqual(json.loads(self.log.read_text()), ["--", str(self.base)])

    def test_missing_and_failing_explorer(self):
        for explorer in [str(self.base / "missing"), "/usr/bin/false"]:
            self.tmux("set-option", "-g", "@od-explorer", explorer)
            result = subprocess.run(
                [str(ROOT / "scripts/open-directory.sh"), str(self.base)],
                env=self.env, capture_output=True)
            self.assertEqual(result.returncode, 1)

    def test_key_sequence_and_cancellation(self):
        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        client = subprocess.Popen(
            ["tmux", "-S", self.socket, "attach-session", "-t", "test"],
            stdin=slave, stdout=slave, stderr=slave,
            env=dict(self.env, TERM="xterm-256color"))

        def stop_client():
            if client.poll() is None:
                client.terminate()
            client.wait(timeout=5)

        self.addCleanup(stop_client)

        def wait_for(predicate):
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                if predicate():
                    return
                time.sleep(0.02)
            self.fail("tmux client did not reach the expected state")

        wait_for(lambda: bool(self.tmux("list-clients").stdout.strip()))

        def table():
            return self.tmux("list-clients", "-F", "#{client_key_table}").stdout.strip()

        for cancel in [b"\x1b", b"z"]:
            os.write(master, b"\x02o")
            wait_for(lambda: table() == "tmux-od")
            os.write(master, cancel)
            wait_for(lambda: table() == "root")
            self.assertFalse(self.log.exists())

        original = self.tmux("display-message", "-p", "#{pane_id}").stdout.strip()
        self.tmux("split-window", "-h", "-d", "-c", str(self.base))
        os.write(master, b"\x02oo")
        wait_for(lambda: self.tmux("display-message", "-p", "#{pane_id}").stdout.strip()
                 != original)
        os.write(master, b"\x02od")
        wait_for(self.log.exists)
        self.assertEqual(json.loads(self.log.read_text()), ["--", str(self.base)])
        wait_for(lambda: table() == "root")


if __name__ == "__main__":
    unittest.main(verbosity=2)
