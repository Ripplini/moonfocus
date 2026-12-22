import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from moonfocus.pack import CharacterPack, PackError


def make_pack(root: Path, states=("idle", "working")):
    root.mkdir(parents=True, exist_ok=True)
    state_map = {}
    for state in states:
        filename = f"{state}.png"
        Image.new("RGBA", (16, 16), (255, 0, 0, 255)).save(root / filename)
        state_map[state] = filename
    manifest = {"name": "测试角色", "author": "tester", "states": state_map}
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return root


class TestCharacterPack(unittest.TestCase):
    def test_builtin_pack_placeholder_png(self):
        pack = CharacterPack()
        self.assertTrue(pack.describe()["builtin"])
        data = pack.image_bytes("working")
        self.assertTrue(data.startswith(b"\x89PNG"))

    def test_loads_moonpack_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            pack = CharacterPack(make_pack(Path(tmp) / "pack"))
            self.assertEqual(pack.name, "测试角色")
            self.assertEqual(pack.resolve_state("working"), "working")

    def test_missing_state_falls_back_to_idle(self):
        with tempfile.TemporaryDirectory() as tmp:
            pack = CharacterPack(make_pack(Path(tmp) / "pack"))
            self.assertEqual(pack.resolve_state("done"), "idle")
            self.assertEqual(pack.image_bytes("done"), pack.image_bytes("idle"))

    def test_missing_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PackError):
                CharacterPack(Path(tmp))

    def test_missing_idle_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PackError):
                CharacterPack(make_pack(Path(tmp) / "pack", states=("working",)))

    def test_missing_image_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(Path(tmp) / "pack")
            (root / "working.png").unlink()
            with self.assertRaises(PackError):
                CharacterPack(root)


if __name__ == "__main__":
    unittest.main()
