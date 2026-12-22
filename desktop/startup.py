from __future__ import annotations

import os
import plistlib
import shlex
import sys
from pathlib import Path

_APP_NAME = "WriteBetter"
_MAC_LABEL = "com.writebetter.app"
_WIN_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def startup_supported() -> bool:
    return sys.platform in {"win32", "darwin", "linux"}


def startup_enabled() -> bool:
    if sys.platform == "win32":
        return _startup_enabled_windows()
    if sys.platform == "darwin":
        return _startup_enabled_macos()
    if sys.platform == "linux":
        return _startup_enabled_linux()
    return False


def apply_startup_setting(enabled: bool) -> None:
    if sys.platform == "win32":
        _apply_windows(enabled)
        return
    if sys.platform == "darwin":
        _apply_macos(enabled)
        return
    if sys.platform == "linux":
        _apply_linux(enabled)
        return
    if enabled:
        raise RuntimeError("Start at login is not supported on this platform.")


def _launch_args() -> list[str]:
    if getattr(sys, "frozen", False):
        return [str(Path(sys.executable).resolve())]
    script_path = Path(__file__).resolve().parent.parent / "main.py"
    return [sys.executable, str(script_path)]


def _launch_command_windows() -> str:
    return " ".join(f'"{arg}"' for arg in _launch_args())


def _launch_agent_path() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{_MAC_LABEL}.plist"


def _linux_autostart_path() -> Path:
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return config_home / "autostart" / "writebetter.desktop"


def _startup_enabled_windows() -> bool:
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _WIN_RUN_KEY, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, _APP_NAME)
            return True
    except FileNotFoundError:
        return False


def _apply_windows(enabled: bool) -> None:
    import winreg

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _WIN_RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, _APP_NAME, 0, winreg.REG_SZ, _launch_command_windows())
            return
        try:
            winreg.DeleteValue(key, _APP_NAME)
        except FileNotFoundError:
            pass


def _startup_enabled_macos() -> bool:
    return _launch_agent_path().exists()


def _apply_macos(enabled: bool) -> None:
    agent_path = _launch_agent_path()
    if enabled:
        agent_path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "Label": _MAC_LABEL,
            "ProgramArguments": _launch_args(),
            "RunAtLoad": True,
            "KeepAlive": False,
            "ProcessType": "Background",
            "EnvironmentVariables": {
                "PATH": os.environ.get("PATH", ""),
            },
        }
        with agent_path.open("wb") as f:
            plistlib.dump(data, f)
        return

    if agent_path.exists():
        agent_path.unlink()


def _startup_enabled_linux() -> bool:
    return _linux_autostart_path().exists()


def _apply_linux(enabled: bool) -> None:
    desktop_path = _linux_autostart_path()
    if not enabled:
        if desktop_path.exists():
            desktop_path.unlink()
        return

    desktop_path.parent.mkdir(parents=True, exist_ok=True)
    executable = shlex.join(_launch_args())
    desktop_path.write_text(
        "\n".join(
            [
                "[Desktop Entry]",
                "Type=Application",
                "Name=WriteBetter",
                "Comment=Rewrite selected text with your preferred LLM",
                f"Exec={executable}",
                "Terminal=false",
                "Categories=Utility;TextTools;",
                "X-GNOME-Autostart-enabled=true",
                "",
            ]
        ),
        encoding="utf-8",
    )
