"""MoonPack 角色包加载：manifest.json + 状态 PNG，缺图回退 idle。

Character-pack loading, compatible with MoonPack packs:
a directory with manifest.json and per-state PNG files.
Missing states fall back to ``idle``.
"""

from __future__ import annotations

import io
import json
from pathlib import Path

CHARACTER_STATES = ["idle", "thinking", "working", "waiting", "done", "error", "click"]

# 内置示例角色每个状态的颜色（无角色包时用占位图）
_PLACEHOLDER_COLORS = {
    "idle": (120, 140, 200),
    "thinking": (160, 140, 210),
    "working": (90, 170, 140),
    "waiting": (230, 180, 90),
    "done": (240, 205, 120),
    "error": (220, 110, 110),
    "click": (240, 170, 200),
}


class PackError(ValueError):
    pass


class CharacterPack:
    """一个角色包。pack_dir 为 None 时使用内置示例角色。"""

    def __init__(self, pack_dir: str | Path | None = None):
        self.pack_dir = Path(pack_dir) if pack_dir else None
        self.name = "示例角色"
        self.author = "MoonFocus"
        self.states: dict[str, str] = {}
        if self.pack_dir is not None:
            self._load()

    def _load(self) -> None:
        manifest_path = self.pack_dir / "manifest.json"
        if not manifest_path.exists():
            raise PackError(f"角色包缺少 manifest.json：{self.pack_dir}")
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise PackError(f"manifest.json 不是合法 JSON：{e}") from e
        states = manifest.get("states") or {}
        if "idle" not in states:
            raise PackError("角色包必须包含 idle 状态图")
        for state, filename in states.items():
            if not (self.pack_dir / filename).exists():
                raise PackError(f"状态图文件不存在：{state} -> {filename}")
        self.name = manifest.get("name") or self.pack_dir.name
        self.author = manifest.get("author") or ""
        self.states = dict(states)

    def resolve_state(self, state: str) -> str:
        """缺图回退 idle。"""
        if self.pack_dir is None:
            return state if state in _PLACEHOLDER_COLORS else "idle"
        return state if state in self.states else "idle"

    def image_bytes(self, state: str) -> bytes:
        """返回某状态图的 PNG 字节（自动回退 idle）。"""
        resolved = self.resolve_state(state)
        if self.pack_dir is not None:
            return (self.pack_dir / self.states[resolved]).read_bytes()
        return _placeholder_png(resolved)

    def describe(self) -> dict:
        return {
            "name": self.name,
            "author": self.author,
            "builtin": self.pack_dir is None,
            "states": sorted(self.states) if self.pack_dir else sorted(_PLACEHOLDER_COLORS),
        }


def _placeholder_png(state: str, size: int = 256) -> bytes:
    """用 Pillow 画一张简单的月亮占位图，不提交任何二进制素材。"""
    from PIL import Image, ImageDraw

    color = _PLACEHOLDER_COLORS.get(state, _PLACEHOLDER_COLORS["idle"])
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 月亮：大圆减去偏移圆
    d.ellipse([40, 40, size - 40, size - 40], fill=color + (255,))
    d.ellipse([100, 20, size - 10, size - 70], fill=(0, 0, 0, 0))
    # 眼睛
    eye_y = size // 2
    if state == "done":
        d.arc([80, eye_y - 14, 108, eye_y + 14], 0, 180, fill=(40, 40, 60, 255), width=5)
        d.arc([120, eye_y - 14, 148, eye_y + 14], 0, 180, fill=(40, 40, 60, 255), width=5)
    else:
        d.ellipse([88, eye_y - 8, 102, eye_y + 8], fill=(40, 40, 60, 255))
        d.ellipse([126, eye_y - 8, 140, eye_y + 8], fill=(40, 40, 60, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
