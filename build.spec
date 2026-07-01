# -*- mode: python ; coding: utf-8 -*-
# Cross-platform PyInstaller spec for RAG PDF Chat.
#
# Why a hand-written spec instead of `nicegui-pack`: chromadb 1.x loads a
# compiled Rust binding (`chromadb.api.rust` -> `chromadb_rust_bindings`)
# lazily, so PyInstaller's automatic analysis never sees it and the packaged
# app crashes with "No module named 'chromadb.api.rust'". We force-collect the
# native packages (chromadb, its Rust binding, and the embedding stack) so
# everything they load at runtime is bundled.
#
# Windows -> single-file .exe.  macOS -> .app bundle.

import importlib.util
import os
import sys

from PyInstaller.utils.hooks import collect_all

# Bundle NiceGUI's web assets (same as `nicegui-pack --add-data nicegui;nicegui`),
# located dynamically so this works on any machine and on CI runners.
nicegui_dir = os.path.dirname(importlib.util.find_spec("nicegui").origin)
datas = [(nicegui_dir, "nicegui")]
binaries = []
hiddenimports = []

# Packages that load compiled extensions / data files at runtime and need to be
# collected wholesale (submodules + binaries + data + metadata).
for pkg in (
    "chromadb",
    "chromadb_rust_bindings",
    "fastembed",
    "onnxruntime",
    "tokenizers",
):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    # macOS: one-dir build wrapped in a .app bundle.
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name="RAG-PDF-Chat",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=True,
        upx_exclude=[],
        name="RAG-PDF-Chat",
    )
    app = BUNDLE(
        coll,
        name="RAG-PDF-Chat.app",
        icon=None,
        bundle_identifier="com.ragpdfchat.app",
    )
else:
    # Windows: single-file executable.
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name="RAG-PDF-Chat",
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
