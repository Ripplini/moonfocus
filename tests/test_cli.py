import unittest
from unittest.mock import MagicMock, patch

from moonfocus import cli


class TestDefaultBehavior(unittest.TestCase):
    def test_default_args_open_browser_on_8765(self):
        args = cli.default_args()
        self.assertTrue(args.open_browser)
        self.assertEqual(args.host, "127.0.0.1")
        self.assertEqual(args.port, 8765)
        self.assertIs(args.func, cli.cmd_serve)

    def test_main_no_args_uses_default(self):
        with patch.object(cli, "cmd_serve", return_value=0) as mock_serve:
            # default_args binds func at creation; patch via default_args instead
            with patch.object(cli, "default_args") as mock_default:
                mock_default.return_value.func = mock_serve
                self.assertEqual(cli.main([]), 0)
                mock_serve.assert_called_once()

    def test_cmd_serve_opens_browser_when_flag_set(self):
        args = cli.default_args()
        fake_server = MagicMock()
        fake_server.serve_forever.side_effect = KeyboardInterrupt
        opened = []
        with patch.object(cli, "serve", return_value=fake_server), \
             patch.object(cli.threading, "Timer") as mock_timer:
            mock_timer.side_effect = lambda delay, fn, args=(): MagicMock(
                start=lambda: fn(*args))
            result = cli.cmd_serve(args, open_browser=opened.append)
        self.assertEqual(result, 0)
        self.assertEqual(opened, ["http://127.0.0.1:8765"])

    def test_cmd_serve_no_browser_by_default(self):
        args = cli.default_args()
        args.open_browser = False
        fake_server = MagicMock()
        fake_server.serve_forever.side_effect = KeyboardInterrupt
        opened = []
        with patch.object(cli, "serve", return_value=fake_server):
            cli.cmd_serve(args, open_browser=opened.append)
        self.assertEqual(opened, [])


if __name__ == "__main__":
    unittest.main()
