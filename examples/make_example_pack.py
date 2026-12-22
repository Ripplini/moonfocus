"""生成示例角色包 examples/demo-pack（素材由脚本生成，不提交二进制图片）。

用法：python examples/make_example_pack.py
生成的是 MoonPack 兼容格式：manifest.json + 各状态 PNG。
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

STATES = {
    "idle": (120, 140, 200),
    "working": (90, 170, 140),
    "waiting": (230, 180, 90),
    "done": (240, 205, 120),
}


def draw(state: str, color, size: int = 256) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([40, 40, size - 40, size - 40], fill=color + (255,))
    d.ellipse([100, 20, size - 10, size - 70], fill=(0, 0, 0, 0))
    eye_y = size // 2
    if state == "done":
        d.arc([80, eye_y - 14, 108, eye_y + 14], 0, 180, fill=(40, 40, 60, 255), width=5)
        d.arc([120, eye_y - 14, 148, eye_y + 14], 0, 180, fill=(40, 40, 60, 255), width=5)
    else:
        d.ellipse([88, eye_y - 8, 102, eye_y + 8], fill=(40, 40, 60, 255))
        d.ellipse([126, eye_y - 8, 140, eye_y + 8], fill=(40, 40, 60, 255))
    return img


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = Path(__file__).parent / "demo-pack"
    out.mkdir(exist_ok=True)
    states = {}
    for state, color in STATES.items():
        filename = f"{state}.png"
        draw(state, color).save(out / filename)
        states[state] = filename
    manifest = {
        "name": "示例月亮",
        "author": "MoonFocus",
        "version": "1.0.0",
        "scale": 1.0,
        "states": states,
        "lines": {},
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"示例角色包已生成：{out}")


if __name__ == "__main__":
    main()
