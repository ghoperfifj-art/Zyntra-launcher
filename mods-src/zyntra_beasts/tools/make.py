"""Writes the whole mod: python make.py (needs Pillow). The result, assets/, data/ and icon.png, is kept in git beside it:
the launcher's build only packs it."""
import json
import pathlib
import shutil

import beasts
import halls
import ores

ROOT = pathlib.Path(__file__).resolve().parent.parent
ID = ores.ID


def main():
    for d in ("assets", "data"):
        shutil.rmtree(ROOT / d, ignore_errors=True)
    lang = {"ru_ru": {}, "en_us": {}}
    seen = set()

    def text(path, body, again=False):
        p = ROOT / path
        assert again or path not in seen, f"written twice: {path}"
        seen.add(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8", newline="\n")

    def w(path, value, again=False):
        text(path, json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", again)

    def png(name, im, folder=f"assets/{ID}/textures"):
        p = ROOT / folder / f"{name}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p, optimize=True)

    def raw(path, data):
        assert path not in seen, f"written twice: {path}"
        seen.add(path)
        p = ROOT / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    tab, ore_ids = ores.build(w, png, lang)
    tab = beasts.build(w, text, png, lang, ore_ids) + tab
    halls.files(w, raw, lang)
    w(f"data/{ID}/horizon/creative_tab/main.json", {"title": f"itemGroup.{ID}", "icon": tab[0], "items": tab})
    lang["ru_ru"][f"itemGroup.{ID}"] = "Zyntra: звери и руды"
    lang["en_us"][f"itemGroup.{ID}"] = "Zyntra: beasts and ores"
    for code, texts in lang.items():
        w(f"assets/{ID}/lang/{code}.json", dict(sorted(texts.items())))
    files = [p for d in ("assets", "data") for p in (ROOT / d).rglob("*") if p.is_file()]
    print(len(files), "files,", sum(p.stat().st_size for p in files) // 1024, "KiB")


main()
