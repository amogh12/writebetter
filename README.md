# WriteBetter

[![Release Builds](https://img.shields.io/github/actions/workflow/status/amogh12/writebetter/release.yml?label=release%20builds)](https://github.com/amogh12/writebetter/actions/workflows/release.yml)
[![Latest Release](https://img.shields.io/github/v/release/amogh12/writebetter)](https://github.com/amogh12/writebetter/releases)

![WriteBetter Icon](assets/icon_256.png)

WriteBetter is a desktop writing assistant that rewrites selected text instantly with your preferred LLM.  
Select text anywhere, trigger WriteBetter, and paste back a cleaner version in one click.

## Features

- Global trigger (`Ctrl+Shift+F10` by default) from any app
- Multiple rewrite variants in a fast popup
- One-click replace into the original app
- Provider switching (OpenAI, Anthropic, Google, OpenRouter, NVIDIA NIM, local Ollama)
- Secure key storage via OS credential manager
- **Start on login** setting in-app

## Quick start (source)

### 1) Install prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

### 2) Clone and install

```bash
git clone https://github.com/amogh12/writebetter.git
cd writebetter
uv sync
```

### 3) Run

```bash
uv run python main.py
```

Look for the WriteBetter tray icon, then open **Settings** to add your API key.

## Settings

Open the tray icon menu → **Settings**.

You can configure:

- Trigger mode (`Hotkey` or `Ctrl+C`)
- Hotkey combo
- Number of variants
- Default rewrite instructions
- Active provider
- API keys (stored in Windows Credential Manager / macOS Keychain)
- **Start WriteBetter when I sign in**

## Local builds

```bash
uv sync --group dev
uv run pyinstaller writebetter.spec --noconfirm
```

Output is created under `dist/`:

- Windows: `dist\WriteBetter\WriteBetter.exe`
- macOS: `dist/WriteBetter.app`
- Linux: `dist/WriteBetter/WriteBetter`

## Platform notes

- **Windows:** Windows 10/11; no extra system packages are required.
- **macOS:** Accessibility and Input Monitoring permission are required for global shortcuts and simulated copy/paste. An unsigned local build may require approval in System Settings.
- **Linux:** supported on an X11 desktop session. Install `xclip` or `xsel` for clipboard access, and use a running Secret Service/GNOME Keyring or KWallet for API-key storage. Native Wayland global keyboard control is not reliably supported by `pynput`.

Start-on-login is supported on all three platforms. Linux uses the desktop's XDG Autostart directory.

## GitHub releases

The release workflow at `.github/workflows/release.yml` builds on each platform natively:

How it works:

1. Push a version tag like `v1.0.0`
2. GitHub Actions builds Windows, macOS, and Linux bundles
3. It attaches all platform archives to the GitHub Release automatically

Create a release:

```bash
git tag v1.0.0
git push origin v1.0.0
```

You can also run the workflow manually from **Actions** using `workflow_dispatch`.

## Configuration reference

`config.json` values:

- `trigger`
- `hotkey`
- `num_variants`
- `key_sleep_ms`
- `start_on_login`
- `default_instructions`
- `providers`
- `active_provider`

Use `config.example.json` as a template.

## Project layout

- `main.py` — app entrypoint
- `core/` — config, provider clients, rewrite generation
- `desktop/` — tray, popup, hotkey, settings, startup integration
- `assets/` — app icons and branding assets
- `writebetter.spec` — PyInstaller spec

## Troubleshooting

- - **Hotkey does nothing on macOS:** grant Accessibility and Input Monitoring permission.
- **Hotkey/clipboard does not work on Linux:** use an X11 session and install `xclip` or `xsel`.
- **Variants appear but paste fails:** keep focus on the target app before choosing a variant.
- **NVIDIA NIM timeouts:** increase provider `timeout` in `config.json` (for example `180`).
- **Missing dependencies:** rerun `uv sync`.
