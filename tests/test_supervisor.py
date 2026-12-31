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
        import http.server
        import threading

        class CheckHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == '/__support/check.js':
                    body = b'const ok = typeof SharedArrayBuffer !== "undefined";'
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/javascript')
                    self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(404)
                    self.end_headers()

            def log_message(self, *_args):
                pass

        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), CheckHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f'http://127.0.0.1:{server.server_port}/__support/check.js'
            cmd = ['curl', '-s', '-f', '--connect-timeout', '1', url]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertIn("SharedArrayBuffer", result.stdout)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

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
