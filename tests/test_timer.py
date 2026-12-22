import unittest

from moonfocus.timer import Phase, PomodoroTimer


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class TestPomodoroTimer(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.timer = PomodoroTimer(focus_seconds=100, break_seconds=20, clock=self.clock)

    def test_starts_idle_with_idle_character(self):
        self.assertEqual(self.timer.phase, Phase.IDLE)
        self.assertEqual(self.timer.character_state, "idle")
        self.assertEqual(self.timer.remaining_seconds(), 100)

    def test_focus_counts_down(self):
        self.timer.start()
        self.assertEqual(self.timer.phase, Phase.FOCUS)
        self.assertEqual(self.timer.character_state, "working")
        self.clock.advance(30)
        self.assertEqual(self.timer.remaining_seconds(), 70)

    def test_pause_freezes_remaining(self):
        self.timer.start()
        self.clock.advance(30)
        self.timer.pause()
        self.clock.advance(999)
        self.assertEqual(self.timer.remaining_seconds(), 70)
        self.assertEqual(self.timer.phase, Phase.FOCUS)

    def test_resume_after_pause(self):
        self.timer.start()
        self.clock.advance(30)
        self.timer.pause()
        self.timer.start()
        self.clock.advance(10)
        self.assertEqual(self.timer.remaining_seconds(), 60)

    def test_focus_end_switches_to_break_and_counts(self):
        self.timer.start()
        self.clock.advance(100)
        snap = self.timer.snapshot()
        self.assertEqual(snap["phase"], "break")
        self.assertEqual(snap["character_state"], "waiting")
        self.assertEqual(snap["completed_focus"], 1)
        self.assertTrue(snap["water_reminder"])

    def test_break_end_is_done(self):
        self.timer.start()
        self.clock.advance(120)
        self.assertEqual(self.timer.phase, Phase.DONE)
        self.assertEqual(self.timer.character_state, "done")
        self.assertFalse(self.timer.running)

    def test_done_can_start_next_round(self):
        self.timer.start()
        self.clock.advance(120)
        self.timer.start()
        self.assertEqual(self.timer.phase, Phase.FOCUS)
        self.assertEqual(self.timer.completed_focus, 1)

    def test_reset_keeps_completed_count(self):
        self.timer.start()
        self.clock.advance(100)
        self.timer.reset()
        self.assertEqual(self.timer.phase, Phase.IDLE)
        self.assertEqual(self.timer.completed_focus, 1)
        self.assertEqual(self.timer.remaining_seconds(), 100)

    def test_skip_focus_goes_to_break(self):
        self.timer.start()
        self.timer.skip()
        self.assertEqual(self.timer.phase, Phase.BREAK)
        self.assertEqual(self.timer.completed_focus, 1)
        self.timer.skip()
        self.assertEqual(self.timer.phase, Phase.DONE)

    def test_invalid_durations_rejected(self):
        with self.assertRaises(ValueError):
            PomodoroTimer(focus_seconds=0)
        with self.assertRaises(ValueError):
            PomodoroTimer(break_seconds=-1)


if __name__ == "__main__":
    unittest.main()
