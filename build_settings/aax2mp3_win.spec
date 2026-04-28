# -*- mode: python ; coding: utf-8 -*-
a = Analysis(
    ['aax2mp3.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('backend', 'backend'),
    ],
    hiddenimports=[
        'backend',
        'backend.aax2mp3',
        'backend.rename',
        'backend.spreadImg',
        'mutagen',
        'PIL',
    ],
    ...
)

pyz = PYZ(a.pure)

# --- Windows: onefile .exe ---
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
    icon='icon.ico',
)

