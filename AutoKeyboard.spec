# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

root = Path(SPECPATH)
a = Analysis([str(root / 'main.py')], pathex=[str(root / 'src')],
             binaries=[], datas=[], hiddenimports=[], excludes=['pytest', 'tkinter'])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [],
          name='AutoKeyboard', debug=False, strip=False, upx=False,
          console=False, uac_admin=False)
