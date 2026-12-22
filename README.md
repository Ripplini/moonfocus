# MoonFocus · 月亮专注 🌙🍅

角色陪伴版番茄钟：专注时角色陪你一起工作，休息时提醒你喝水。
角色状态图兼容 [MoonPack](https://github.com/Ripplini/moonpack) 角色包格式，
可以用你自己的 OC 立绘当陪伴角色。

A character-companion Pomodoro timer. Your character works alongside you
during focus time and reminds you to drink water on breaks.
Compatible with MoonPack character packs.

## 功能

- 25 分钟专注 / 5 分钟休息，可自定义时长
- 开始 / 暂停 / 继续 / 跳过 / 重置
- 阶段对应角色状态图：待机 `idle` → 专注 `working` → 休息 `waiting` → 完成 `done`，缺图自动回退 `idle`
- 完成番茄计数，休息时轮换喝水提醒文案
- 本地网页界面 + 终端计时两种模式
- 加载 MoonPack 角色包目录；没有角色包时用内置示例角色

## 下载（推荐）

Windows 用户直接下载 exe，双击运行，不用装 Python：

👉 [下载 MoonFocus.exe](https://github.com/Ripplini/moonfocus/releases/latest)

双击后会自动打开浏览器进入番茄钟界面（http://127.0.0.1:8765），
关掉黑色窗口即退出。

Windows: just download `MoonFocus.exe` from
[Releases](https://github.com/Ripplini/moonfocus/releases/latest) and
double-click it. No Python needed; your browser opens automatically.

## 开发者安装

```bash
pip install git+https://github.com/Ripplini/moonfocus
```

或从源码：

```bash
git clone https://github.com/Ripplini/moonfocus
cd moonfocus
pip install .
```

只需要 Python 3.10+ 和 Pillow。自己打包 exe：

```bash
pip install pyinstaller
python scripts/make_icon.py
pyinstaller moonfocus.spec   # 产物 dist/MoonFocus.exe
```

## 使用

启动网页界面（浏览器打开 http://127.0.0.1:8765）：

```bash
moonfocus serve
moonfocus serve --pack ./my-character-pack --focus 25 --break 5
```

终端计时：

```bash
moonfocus run
moonfocus run --focus 50 --break 10
```

校验角色包：

```bash
moonfocus check ./my-character-pack
```

生成示例角色包试试：

```bash
python examples/make_example_pack.py
moonfocus serve --pack examples/demo-pack
```

## 角色包格式

与 MoonPack 相同：一个目录，里面有 `manifest.json` 和各状态 PNG。

```json
{
  "name": "我的角色",
  "author": "you",
  "states": {
    "idle": "idle.png",
    "working": "working.png",
    "waiting": "waiting.png",
    "done": "done.png"
  }
}
```

`idle` 必填，其余状态缺图时自动回退到 `idle`。
用 MoonPack 的 `pack` 命令可以把立绘直接做成这种角色包。

## 开发

```bash
pip install .
PYTHONPATH=src python -m unittest discover -s tests -v
```

## 许可证

代码采用 MIT 许可证。角色包中的角色素材（立绘等）版权归其作者所有，
不在 MIT 许可证范围内。

Code is MIT licensed. Character artwork in packs belongs to its authors
and is not covered by the MIT license.
