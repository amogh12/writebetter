import json
import keyring
import os
import sys
from pathlib import Path

def _config_path() -> Path:
    if getattr(sys, "frozen", False):
        if sys.platform == "win32":
            base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
            return base / "WriteBetter" / "config.json"
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Application Support" / "WriteBetter" / "config.json"
        config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        return config_home / "writebetter" / "config.json"
    return Path(__file__).parent.parent / "config.json"

_CONFIG_PATH = _config_path()


def load_config() -> dict:
    if not _CONFIG_PATH.exists() and getattr(sys, "frozen", False):
        bundle_dir = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        template_path = bundle_dir / "config.example.json"
        if not template_path.exists():
            raise FileNotFoundError(f"Packaged configuration template not found: {template_path}")
        _CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        _CONFIG_PATH.write_bytes(template_path.read_bytes())
    with open(_CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_config(cfg: dict) -> None:
    _CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def get_api_key(key_ref: str) -> str:
    try:
        return keyring.get_password("writebetter", key_ref) or ""
    except Exception as exc:
        raise RuntimeError(
            "The operating system credential store is unavailable. "
            "Install or unlock your system keyring and try again."
        ) from exc


def set_api_key(key_ref: str, key: str) -> None:
    try:
        keyring.set_password("writebetter", key_ref, key)
    except Exception as exc:
        raise RuntimeError(
            "The operating system credential store could not save this API key. "
            "Install or unlock your system keyring and try again."
        ) from exc


def get_active_provider_cfg(cfg: dict) -> dict | None:
    active = cfg.get("active_provider")
    for p in cfg.get("providers", []):
        if p["id"] == active:
            return p
    return None


def make_provider(provider_cfg: dict):
    from core.providers.openai_compat import OpenAICompatProvider
    from core.providers.anthropic import AnthropicProvider

    key_ref = provider_cfg.get("key_ref", "")
    api_key = get_api_key(key_ref)
    base_url = provider_cfg["base_url"]
    timeout = int(provider_cfg.get("timeout", 60))

    if provider_cfg["type"] == "anthropic":
        return AnthropicProvider(base_url, api_key, timeout=timeout)
    return OpenAICompatProvider(base_url, api_key, timeout=timeout)
