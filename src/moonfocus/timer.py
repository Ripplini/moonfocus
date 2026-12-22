"""番茄计时核心逻辑：纯状态机，不依赖真实时钟，可完整单元测试。

Pomodoro core: a pure state machine with an injectable clock,
so every transition can be unit-tested without waiting.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum


class Phase(Enum):
    IDLE = "idle"        # 未开始 / 已重置
    FOCUS = "focus"      # 专注中
    BREAK = "break"      # 休息中
    DONE = "done"        # 一轮休息结束，等待下一轮


# 阶段 -> 角色状态图（MoonPack 角色包状态名）
PHASE_TO_CHARACTER_STATE = {
    Phase.IDLE: "idle",
    Phase.FOCUS: "working",
    Phase.BREAK: "waiting",
    Phase.DONE: "done",
}

WATER_REMINDERS = [
    "喝口水吧，月亮看着你呢 🌙",
    "站起来伸个懒腰，顺便喝水 💧",
    "眼睛离开屏幕一会儿，喝口水 👀",
    "休息时间到，补水补水 🥤",
]


@dataclass
class PomodoroTimer:
    """一个可暂停、可重置的番茄计时器。

    focus_seconds / break_seconds: 每阶段时长（秒）。
    clock: 返回单调时间的函数，测试时可注入假时钟。
    """

    focus_seconds: float = 25 * 60
    break_seconds: float = 5 * 60
    clock: object = field(default=time.monotonic, repr=False)

    _phase: Phase = Phase.IDLE
    running: bool = False
    completed_focus: int = 0          # 已完成的专注轮数
    _phase_started_at: float = 0.0    # 当前阶段开始时刻（clock 时间）
    _paused_remaining: float = 0.0    # 暂停时冻结的剩余秒数

    def __post_init__(self):
        if self.focus_seconds <= 0 or self.break_seconds <= 0:
            raise ValueError("focus_seconds and break_seconds must be positive")
        self._paused_remaining = self.focus_seconds

    @property
    def phase(self) -> Phase:
        self._advance_if_needed()
        return self._phase

    # ---------- 内部 ----------
    def _phase_duration(self) -> float:
        if self._phase is Phase.BREAK:
            return self.break_seconds
        return self.focus_seconds

    def _advance_if_needed(self) -> None:
        """运行中且当前阶段到时，则自动切换阶段（可连续跨越）。"""
        while self.running and self._phase in (Phase.FOCUS, Phase.BREAK):
            elapsed = self.clock() - self._phase_started_at
            duration = self._phase_duration()
            if elapsed < duration:
                break
            overflow = elapsed - duration
            if self._phase is Phase.FOCUS:
                self.completed_focus += 1
                self._phase = Phase.BREAK
                self._phase_started_at = self.clock() - overflow
            else:
                self._phase = Phase.DONE
                self.running = False
                self._paused_remaining = self.focus_seconds

    # ---------- 操作 ----------
    def start(self) -> None:
        """开始或继续。IDLE/DONE 时开始新一轮专注。"""
        self._advance_if_needed()
        if self.running:
            return
        if self._phase in (Phase.IDLE, Phase.DONE):
            self._phase = Phase.FOCUS
            self._paused_remaining = self.focus_seconds
        duration = self._phase_duration()
        self._phase_started_at = self.clock() - (duration - self._paused_remaining)
        self.running = True

    def pause(self) -> None:
        self._advance_if_needed()
        if not self.running:
            return
        self._paused_remaining = self.remaining_seconds()
        self.running = False

    def reset(self) -> None:
        """回到 IDLE，清空本轮进度（完成计数保留）。"""
        self._advance_if_needed()
        self._phase = Phase.IDLE
        self.running = False
        self._paused_remaining = self.focus_seconds

    def skip(self) -> None:
        """跳过当前阶段：专注→休息，休息→完成。"""
        self._advance_if_needed()
        if self._phase is Phase.FOCUS:
            self.completed_focus += 1
            self._phase = Phase.BREAK
            self._paused_remaining = self.break_seconds
            if self.running:
                self._phase_started_at = self.clock()
        elif self._phase is Phase.BREAK:
            self._phase = Phase.DONE
            self.running = False
            self._paused_remaining = self.focus_seconds

    # ---------- 查询 ----------
    def remaining_seconds(self) -> float:
        self._advance_if_needed()
        if self._phase in (Phase.IDLE, Phase.DONE):
            return self.focus_seconds
        if not self.running:
            return max(0.0, self._paused_remaining)
        elapsed = self.clock() - self._phase_started_at
        return max(0.0, self._phase_duration() - elapsed)

    @property
    def character_state(self) -> str:
        self._advance_if_needed()
        return PHASE_TO_CHARACTER_STATE[self._phase]

    @property
    def water_reminder(self) -> str:
        """休息阶段的喝水提醒，按完成轮数轮换文案。"""
        return WATER_REMINDERS[self.completed_focus % len(WATER_REMINDERS)]

    def snapshot(self) -> dict:
        self._advance_if_needed()
        remaining = self.remaining_seconds()
        total = self.break_seconds if self._phase is Phase.BREAK else self.focus_seconds
        return {
            "phase": self._phase.value,
            "running": self.running,
            "remaining_seconds": round(remaining, 1),
            "total_seconds": total,
            "completed_focus": self.completed_focus,
            "character_state": self.character_state,
            "water_reminder": self.water_reminder if self._phase is Phase.BREAK else "",
        }
