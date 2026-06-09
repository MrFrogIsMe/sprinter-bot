# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec — 產出選單列常駐的 SprinterBot.app
#
# build:
#     ./venv-fw/bin/pyinstaller --noconfirm SprinterBot.spec
# 產出: dist/SprinterBot.app

block_cipher = None

a = Analysis(
    ["sprinter_app.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=["rumps", "pynput", "pynput.keyboard._darwin", "pynput.mouse._darwin", "ApplicationServices", "Quartz"],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="SprinterBot",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,          # GUI / 無終端機
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name="SprinterBot",
)

app = BUNDLE(
    coll,
    name="SprinterBot.app",
    icon=None,
    bundle_identifier="com.pengqize.sprinterbot",
    info_plist={
        "LSUIElement": True,          # 選單列 app，不在 Dock
        "CFBundleName": "SprinterBot",
        "CFBundleDisplayName": "SprinterBot",
        "CFBundleVersion": "1.0.0",
        "CFBundleShortVersionString": "1.0.0",
        "NSAppleEventsUsageDescription": "需要模擬鍵盤以自動操作遊戲。",
    },
)
