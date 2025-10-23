# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['forsure_trader.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets'), ('clientportal.gw', 'clientportal.gw'), ('config', 'config'), ('data', 'data'), ('log', 'log'), ('start_gateway.bat', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='forsure_trader',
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
)
