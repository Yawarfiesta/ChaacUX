"""Fixed commands for the live Power menu, with a fail-closed preview."""

COMMANDS = {
    "Lock": ("/usr/bin/swaylock", "--daemonize"),
    "Log out": ("/usr/bin/niri", "msg", "action", "quit", "--skip-confirmation"),
    "Restart": ("/usr/bin/systemctl", "--check-inhibitors=yes", "reboot"),
    "Shut down": ("/usr/bin/systemctl", "--check-inhibitors=yes", "poweroff"),
}


def live_enabled(env):
    return env.get("CHAACUX_POWER_ACTIONS") == "live" and "CHAACUX_POWER_PREVIEW" not in env


def request_action(action, env, spawn):
    if live_enabled(env):
        return spawn(COMMANDS[action])
    return None
