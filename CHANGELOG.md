# 更新日志 Changelog

## v0.1.0 - 2026-12-22

- Windows exe：Release 提供 MoonFocus.exe，双击即启动网页界面并自动打开浏览器，无需安装 Python
- 无参数运行默认启动网页界面（有参数时保持原 CLI 行为）
- 新增 PyInstaller 打包配置与 GitHub Actions 自动构建 exe 工作流

- 番茄计时：25/5 默认时长，可自定义，支持开始/暂停/继续/跳过/重置
- 角色陪伴：阶段对应 MoonPack 角色包状态图（idle/working/waiting/done），缺图回退 idle
- 本地网页界面（`moonfocus serve`）与终端计时（`moonfocus run`）
- 完成番茄计数与喝水提醒文案
- 角色包校验命令 `moonfocus check`，附示例角色包生成脚本
- 19 个单元测试（计时逻辑、角色包加载、网页接口）

- Pomodoro timer with customizable focus/break durations
- Character companion using MoonPack pack states, with idle fallback
- Local web UI and terminal mode, completed-count and water reminders
- Pack validation command and example pack generator
- 19 unit tests
