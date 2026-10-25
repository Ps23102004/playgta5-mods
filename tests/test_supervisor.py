import os
import socket
import subprocess
import time
import unittest
from pathlib import Path

class TestSupervisor(unittest.TestCase):
    def test_find_free_port(self):
        s = socket.socket()
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]
        s.close()
        self.assertGreater(port, 1024)

    def test_gta_server_detection(self):
        # Port 8000 is running verified GTA server
        cmd = ['curl', '-s', '-f', '--connect-timeout', '1', 'http://127.0.0.1:8000/__support/check.js']
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("SharedArrayBuffer", result.stdout)

    def test_lockfile_behavior(self):
        lock_dir = Path.home() / "Library/Application Support/PlayGTA5/test.lock"
        if lock_dir.exists():
            lock_dir.rmdir()
        lock_dir.mkdir(parents=True)
        self.assertTrue(lock_dir.is_dir())
        # Second mkdir should raise FileExistsError
        with self.assertRaises(FileExistsError):
            lock_dir.mkdir()
        lock_dir.rmdir()
        self.assertFalse(lock_dir.exists())

if __name__ == '__main__':
    unittest.main()
