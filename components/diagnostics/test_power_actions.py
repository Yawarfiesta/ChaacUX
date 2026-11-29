import unittest
from unittest.mock import Mock

from power_actions import COMMANDS, request_action


class PowerActionsTests(unittest.TestCase):
    def test_nested_preview_cannot_dispatch_even_with_live_config(self):
        for env in ({}, {"CHAACUX_POWER_ACTIONS": "preview"},
                    {"CHAACUX_POWER_ACTIONS": "live", "CHAACUX_POWER_PREVIEW": "1"}):
            with self.subTest(env=env):
                spawn = Mock()
                for action in COMMANDS:
                    self.assertIsNone(request_action(action, env, spawn))
                spawn.assert_not_called()

    def test_live_commands_are_fixed_and_do_not_force_power_actions(self):
        cases = (
            ("Lock", ("/usr/bin/swaylock", "--daemonize")),
            ("Log out", ("/usr/bin/niri", "msg", "action", "quit", "--skip-confirmation")),
            ("Restart", ("/usr/bin/systemctl", "--check-inhibitors=yes", "reboot")),
            ("Shut down", ("/usr/bin/systemctl", "--check-inhibitors=yes", "poweroff")),
        )
        for action, command in cases:
            with self.subTest(action=action):
                spawn = Mock()
                self.assertIs(request_action(action, {"CHAACUX_POWER_ACTIONS": "live"}, spawn),
                              spawn.return_value)
                spawn.assert_called_once_with(command)

    def test_unknown_action_never_executes(self):
        spawn = Mock()
        with self.assertRaises(KeyError):
            request_action("Unknown", {"CHAACUX_POWER_ACTIONS": "live"}, spawn)
        spawn.assert_not_called()
