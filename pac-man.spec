# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ["pac-man.py"],
    pathex=["."],
    noarchive=False,
)
pyz = PYZ(a.pure)
# creates the executable file from the analyzed scripts and the PYZ archive.
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pac-man",
    console=True,
)
# creates the output folder from all the other parts.
coll = COLLECT(exe, a.binaries, a.datas, upx=False, name="pac-man")
