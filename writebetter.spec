# -*- mode: python ; coding: utf-8 -*-
import sys

from PyInstaller.utils.hooks import collect_all, collect_submodules

pyside6_datas, pyside6_binaries, pyside6_hiddenimports = collect_all('PySide6')
platform_hiddenimports = []
if sys.platform == 'win32':
    platform_hiddenimports = [
        'keyring.backends.Windows',
    ]
elif sys.platform == 'darwin':
    platform_hiddenimports = [
        'keyring.backends.macOS',
    ]
elif sys.platform == 'linux':
    platform_hiddenimports = [
        'keyring.backends.SecretService',
        'keyring.backends.kwallet',
        'keyring.backends.libsecret',
    ]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=pyside6_binaries,
    datas=[
        ('assets', 'assets'),
        ('config.example.json', '.'),
        *pyside6_datas,
    ],
    hiddenimports=[
        *pyside6_hiddenimports,
        *collect_submodules('pynput'),
        *platform_hiddenimports,
        'keyring.backends.fail',
        'keyring.backends.null',
        'pyperclip',
        'ctypes',
        'ctypes.wintypes',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[] if sys.platform == 'darwin' else ['desktop.platform_mac'],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='WriteBetter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # no terminal window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/writebetter.ico' if sys.platform == 'win32' else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='WriteBetter',
)

if sys.platform == 'darwin':
    app = BUNDLE(
        coll,
        name='WriteBetter.app',
        icon='assets/writebetter.icns',
        bundle_identifier='com.writebetter.app',
        info_plist={
            'LSUIElement': True,
            'NSInputMonitoringUsageDescription': 'WriteBetter monitors the configured shortcut to open the rewrite popup.',
            'NSAppleEventsUsageDescription': 'WriteBetter sends copy and paste keyboard events to rewrite selected text.',
        },
    )
