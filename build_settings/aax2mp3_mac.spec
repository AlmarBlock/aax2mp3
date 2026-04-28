# -*- mode: python ; coding: utf-8 -*-

# Achte auf korrekte Pfade relativ zu deinem Speicherort von aax2mp3.spec
a = Analysis(
    ['../aax2mp3.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('../backend', 'backend'),          # backend/ im Root
        # ('../.env', '.'),                 # falls du .env im Root magst
    ],
    hiddenimports=[
        'backend',
        'backend.aax2mp3',
        'backend.rename',
        'backend.spreadImg',
        'mutagen',
        'PIL',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

# --- macOS: onedir mode (kein one-file/app clash) ---
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='aax2mp3',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='../icons/icon.icns',
)

# --- .app Bundle (nur macOS) ---
app = BUNDLE(
    exe,
    name='aax2mp3.app',
    icon='../icons/icon.icns',
    bundle_identifier=None,
)
