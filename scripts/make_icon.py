"""生成 MoonFocus.ico 图标（月亮占位图风格），构建 exe 前运行。

Generates assets/icon.ico. Run before PyInstaller; the .ico itself is
not committed to the repository.
"""

from pathlib import Path

from PIL import Image, ImageDraw


def make_icon(path: Path, size: int = 256) -> Path:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 深蓝夜空圆底
    d.ellipse([8, 8, size - 8, size - 8], fill=(24, 30, 58, 255))
    # 金色月牙：大圆减偏移圆（用夜空色覆盖）
    d.ellipse([52, 40, size - 52, size - 40], fill=(240, 205, 120, 255))
    d.ellipse([96, 28, size - 30, size - 64], fill=(24, 30, 58, 255))
    # 星星
    for x, y, r in [(190, 60, 5), (210, 110, 4), (170, 170, 4), (70, 200, 4)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 230))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="ICO",
             sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    return path


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "icon.ico"
    print(f"icon generated: {make_icon(out)}")
