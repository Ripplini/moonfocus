import json
import threading
import unittest
import urllib.request

from moonfocus.pack import CharacterPack
from moonfocus.timer import PomodoroTimer
from moonfocus.web import serve


class TestWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.timer = PomodoroTimer(focus_seconds=100, break_seconds=20)
        cls.server = serve(cls.timer, CharacterPack(), port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as r:
            return r.status, r.read()

    def post(self, path):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method="POST")
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())

    def test_index_page(self):
        status, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn("MoonFocus", body.decode())

    def test_state_and_controls(self):
        self.post("/api/reset")
        state = json.loads(self.get("/api/state")[1])
        self.assertEqual(state["phase"], "idle")
        state = self.post("/api/start")
        self.assertEqual(state["phase"], "focus")
        self.assertEqual(state["character_state"], "working")
        state = self.post("/api/pause")
        self.assertFalse(state["running"])
        state = self.post("/api/skip")
        self.assertEqual(state["phase"], "break")
        self.assertTrue(state["water_reminder"])

    def test_character_image(self):
        status, body = self.get("/char/working.png")
        self.assertEqual(status, 200)
        self.assertTrue(body.startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
