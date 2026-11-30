"""Fills the :starling module from Starling's sources in horizon-src, as Starling's own build_apk.py
lays out its APK: the Java bridge, the window themes and colours, the assets (prepare-kit.zip,
lowbudget.zip, StarlingVisuals.zip, the diagnostics fonts) and the java/javac launchers
horizon-prepare runs on the phone. The game itself (libhorizon_android.so) and the server engine
(libhorizon_engine.so) come from cargo, copied by the build after this.

    python tools/sync_starling.py --ndk D:/AndroidSdk/ndk/28.2.13676358
"""
import argparse
import importlib.util
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "horizon-src"
ANDROID = SRC / "packaging" / "android"
MODULE = ROOT / "starling" / "src" / "main"


def load_build_apk():
    spec = importlib.util.spec_from_file_location("build_apk", ANDROID / "build_apk.py")
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ANDROID))
    spec.loader.exec_module(module)
    return module


def mirror(src, dst):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ndk", required=True)
    p.add_argument("--abi", default="arm64-v8a")
    args = p.parse_args()
    build_apk = load_build_apk()

    # Java bridge: Starling's own package, so the native code finds its classes.
    mirror(ANDROID / "java", MODULE / "java")

    # Window themes; Zyntra starts Horizon itself, so no home-screen shortcuts.
    mirror(ANDROID / "res", MODULE / "res")
    shutil.rmtree(MODULE / "res" / "xml", ignore_errors=True)
    theme = (SRC / "crates/horizon-theme/src/lib.rs").read_text(encoding="utf-8")
    dark = theme.split("pub const DARK: Palette = Palette {", 1)[1].split("};", 1)[0]
    colors = dict(re.findall(r"(\w+): 0x([0-9a-fA-F]{6})", dark))
    entries = "\n".join(f'    <color name="starling_{n}">#{colors[n]}</color>'
                        for n in ("page", "rule", "ink", "ink_soft", "accent", "on_accent"))
    (MODULE / "res/values/starling-colors.xml").write_text(
        "<!-- Starling's dark palette (crates/horizon-theme), as its build_apk.py writes it. -->\n"
        f"<resources>\n{entries}\n</resources>\n", encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        mirror(build_apk.assets(out), MODULE / "assets")
        libs = build_apk.build_launchers(Path(args.ndk), out, args.abi)
        jni = MODULE / "jniLibs" / args.abi
        jni.mkdir(parents=True, exist_ok=True)
        for name, path in libs.items():
            shutil.copyfile(path, jni / name)
    print("starling module filled from", SRC)


if __name__ == "__main__":
    main()
