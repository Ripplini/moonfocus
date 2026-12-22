"""MoonFocus 命令行入口。

Commands:
  moonfocus serve   启动本地网页界面（默认 http://127.0.0.1:8765）
  moonfocus run     终端计时模式
  moonfocus check   校验角色包能否被 MoonFocus 加载
"""

from __future__ import annotations

import argparse
import sys
import threading
import time
import webbrowser

from .pack import CharacterPack, PackError
from .timer import Phase, PomodoroTimer
from .web import serve


def _ensure_utf8_stdio() -> None:
    """Windows 控制台默认编码（cp1252/GBK）打不出中文和 emoji，先切到 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def _load_pack(path: str | None) -> CharacterPack:
    try:
        return CharacterPack(path)
    except PackError as e:
        print(f"角色包加载失败：{e}", file=sys.stderr)
        raise SystemExit(2)


def _fmt(seconds: float) -> str:
    seconds = int(seconds + 0.999)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def cmd_serve(args, open_browser=None) -> int:
    _ensure_utf8_stdio()
    pack = _load_pack(args.pack)
    timer = PomodoroTimer(args.focus * 60, args.break_ * 60)
    server = serve(timer, pack, host=args.host, port=args.port)
    url = f"http://{args.host}:{args.port}"
    print(f"MoonFocus 已启动：{url}（角色：{pack.name}）")
    if getattr(args, "open_browser", False):
        opener = open_browser or webbrowser.open
        threading.Timer(0.5, opener, args=(url,)).start()
    print("按 Ctrl+C 退出。")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n再见，月亮陪你下次继续专注 🌙")
    return 0


def cmd_run(args) -> int:
    _ensure_utf8_stdio()
    pack = _load_pack(args.pack)
    focus = args.focus_seconds if args.focus_seconds else args.focus * 60
    rest = args.break_seconds if args.break_seconds else args.break_ * 60
    timer = PomodoroTimer(focus, rest)
    print(f"开始专注（角色：{pack.name}），{ _fmt(focus) } 后休息。Ctrl+C 退出。")
    timer.start()
    last_phase = timer.phase
    try:
        while timer.phase is not Phase.DONE:
            if timer.phase is not last_phase:
                last_phase = timer.phase
                if timer.phase is Phase.BREAK:
                    print(f"\n专注完成（第 {timer.completed_focus} 个番茄 🍅）！{timer.water_reminder}")
            label = "专注" if timer.phase is Phase.FOCUS else "休息"
            print(f"\r{label}中 [{timer.character_state}] 剩余 {_fmt(timer.remaining_seconds())}  ",
                  end="", flush=True)
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\n已停止。")
        return 130
    print(f"\n一轮完成，共 {timer.completed_focus} 个番茄。休息好了再来一轮吧 🌙")
    return 0


def cmd_check(args) -> int:
    _ensure_utf8_stdio()
    pack = _load_pack(args.pack)
    info = pack.describe()
    print(f"角色包 OK：{info['name']}（作者：{info['author'] or '未知'}）")
    print(f"状态图：{', '.join(info['states'])}（缺图自动回退 idle）")
    return 0


def default_args():
    """无参数（双击 exe）时的默认行为：启动网页界面并打开浏览器。"""
    return argparse.Namespace(
        pack=None, focus=25, break_=5,
        host="127.0.0.1", port=8765, open_browser=True,
        func=cmd_serve,
    )


def main(argv=None) -> int:
    _ensure_utf8_stdio()
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        args = default_args()
        return args.func(args)
    parser = argparse.ArgumentParser(prog="moonfocus", description="MoonFocus · 角色陪伴版番茄钟")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p):
        p.add_argument("--pack", help="MoonPack 角色包目录（不填用内置示例角色）")
        p.add_argument("--focus", type=float, default=25, help="专注分钟数（默认 25）")
        p.add_argument("--break", dest="break_", type=float, default=5, help="休息分钟数（默认 5）")

    p = sub.add_parser("serve", help="启动本地网页界面")
    add_common(p)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--open-browser", action="store_true", help="启动后自动打开浏览器")
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("run", help="终端计时模式")
    add_common(p)
    p.add_argument("--focus-seconds", type=float, help="专注秒数（测试/短时用，优先于 --focus）")
    p.add_argument("--break-seconds", type=float, help="休息秒数（测试/短时用，优先于 --break）")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("check", help="校验角色包")
    p.add_argument("pack", help="MoonPack 角色包目录")
    p.set_defaults(func=cmd_check)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
