"""scripts/demo.py: stopping the backend that make demo leaves running (R-064, Phase 8 Round 10). No Docker, no real kill."""
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import demo  # noqa: E402


def _listen_loopback(test_case):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    sock.listen(1)
    test_case.addCleanup(sock.close)
    return sock.getsockname()[1]


class StopBackend(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.pid_file = self.dir / "backend.pid"
        self.killed, self.checked = [], []

    def stop(self, in_use):
        def port_in_use(port):
            self.checked.append(port)
            return in_use
        return demo.stop_backend(self.pid_file, 8082, port_in_use=port_in_use, kill=self.killed.append)

    def test_a_pid_file_and_the_port_in_use_stops_the_process_and_removes_the_file(self):
        self.pid_file.write_text("4242", encoding="ascii")
        self.assertEqual(self.stop(True), "stopped")
        self.assertEqual(self.killed, [4242])
        self.assertEqual(self.checked, [8082])
        self.assertFalse(self.pid_file.exists())

    def test_a_pid_file_and_the_port_free_only_removes_the_file(self):
        self.pid_file.write_text("4242", encoding="ascii")
        self.assertEqual(self.stop(False), "stale")
        self.assertEqual(self.killed, [])
        self.assertFalse(self.pid_file.exists())

    def test_no_pid_file_does_nothing(self):
        self.assertEqual(self.stop(True), "none")
        self.assertEqual(self.killed, [])
        self.assertEqual(self.checked, [])                  # not even the port is looked at

    def test_a_pid_file_that_holds_no_pid_is_removed_and_nothing_is_killed(self):
        for text in ("", "abc", "-5", "0"):
            with self.subTest(text=text):
                self.pid_file.write_text(text, encoding="ascii")
                self.assertEqual(self.stop(True), "stale")
                self.assertEqual(self.killed, [])
                self.assertFalse(self.pid_file.exists())

    def test_the_defaults_are_the_demo_pid_file_and_port(self):
        self.assertEqual(demo.PID_FILE, demo.DEMO_DIR / "backend.pid")
        self.assertEqual(demo.WEB_PORT, 8082)
        port = _listen_loopback(self)
        self.pid_file.write_text("77", encoding="ascii")
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 0)

        def fake_kill(pid, sig):
            calls.append((pid, sig))

        with mock.patch.object(demo, "PID_FILE", self.pid_file), mock.patch.object(demo, "WEB_PORT", port), \
                mock.patch.object(subprocess, "run", side_effect=fake_run), \
                mock.patch.object(os, "kill", side_effect=fake_kill):
            self.assertEqual(demo.stop_backend(), "stopped")
        expected = [["taskkill", "/PID", "77", "/T", "/F"]] if os.name == "nt" else [(77, signal.SIGTERM)]
        self.assertEqual(calls, expected)
        self.assertFalse(self.pid_file.exists())


class Wiring(unittest.TestCase):
    """R-064: down and clean stop the backend before Docker or cleanup; serve writes its PID file before serving."""

    def run_command(self, command):
        directory = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, directory, ignore_errors=True)
        pid_file = directory / "backend.pid"
        env_file = directory / ".env.demo"
        pid_file.write_text("77", encoding="ascii")
        env_file.write_text("POSTGRES_PASSWORD=demo-secret\n", encoding="ascii")
        port = _listen_loopback(self)
        events = []

        def fake_run(cmd, **kwargs):
            if cmd[0] == "taskkill":
                events.append(("kill", pid_file.exists()))
            elif cmd[0] == "docker":
                events.append(("docker", tuple(cmd)))
            return subprocess.CompletedProcess(cmd, 0)

        def fake_kill(pid, sig):
            events.append(("kill", pid_file.exists()))

        with mock.patch.object(demo, "DEMO_DIR", directory), mock.patch.object(demo, "PID_FILE", pid_file), \
                mock.patch.object(demo, "ENV_FILE", env_file), mock.patch.object(demo, "WEB_PORT", port), \
                mock.patch.object(shutil, "which", return_value="docker"), \
                mock.patch.object(subprocess, "run", side_effect=fake_run), \
                mock.patch.object(os, "kill", side_effect=fake_kill):
            command()
        return events, directory, pid_file, env_file

    def test_down_stops_the_backend_first(self):
        events, directory, pid_file, env_file = self.run_command(demo.cmd_down)
        self.assertEqual(events[0], ("kill", True))
        self.assertEqual(events[1][0], "docker")
        self.assertEqual(events[1][1][-1], "down")
        self.assertFalse(pid_file.exists())
        self.assertTrue(env_file.exists())
        self.assertTrue(directory.exists())

    def test_clean_stops_the_backend_before_it_removes_anything(self):
        events, directory, pid_file, env_file = self.run_command(demo.cmd_clean)
        self.assertEqual(events[0], ("kill", True))
        self.assertEqual(events[1][0], "docker")
        self.assertEqual(events[1][1][-2:], ("down", "-v"))
        self.assertFalse(pid_file.exists())
        self.assertFalse(directory.exists())
        self.assertFalse(env_file.exists())

    def test_serve_writes_the_pid_file_before_it_serves(self):
        directory = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, directory, ignore_errors=True)
        pid_file = directory / "backend.pid"
        events = []

        class Srv:
            def serve_forever(self, poll_interval):
                pid_text = pid_file.read_text(encoding="ascii") if pid_file.exists() else None
                events.append(("serving", pid_text))

            def server_close(self):
                events.append(("closed", None))

        fake_server = mock.Mock()
        fake_server.make_server.return_value = Srv()
        with mock.patch.object(demo, "DEMO_DIR", directory), mock.patch.object(demo, "PID_FILE", pid_file), \
                mock.patch.dict(os.environ, {demo.PASSWORD_VAR: "x"}), \
                mock.patch.dict(sys.modules, {"serving.server": fake_server}), \
                mock.patch("serving.server", fake_server, create=True):
            demo.cmd_serve()
        self.assertEqual(events, [("serving", str(os.getpid())), ("closed", None)])
        self.assertFalse(pid_file.exists())                             # removed again when it exits normally


if __name__ == "__main__":
    unittest.main()
