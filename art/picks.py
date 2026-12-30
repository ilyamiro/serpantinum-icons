#!/usr/bin/env python3
"""Pins the recommended themes and draws their previews: art/picks.py <download folder>. Needs rsvg-convert, magick and pngquant."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIDE = 96


def github(repo, commit):
    return {"page": f"https://github.com/{repo}", "url": f"https://codeload.github.com/{repo}/tar.gz/{commit}", "name": repo.rpartition("/")[2] + ".tar.gz", "check": "tree256"}


def release(repo, tag, file):
    return {"page": f"https://github.com/{repo}", "url": f"https://github.com/{repo}/releases/download/{tag}/{file}", "name": file, "check": "sha256"}


def pling(number, file):
    return {"pling": number, "page": f"https://www.pling.com/p/{number}", "name": file}


PICKS = [
    ("Papirus", "Papirus Development Team", "GPL-3.0", github("PapirusDevelopmentTeam/papirus-icon-theme", "refs/tags/20260801"), ["Papirus", "Papirus-Dark", "Papirus-Light"]),
    ("Tela", "Vince Liuice", "GPL-3.0", pling(1279924, "01-Tela.tar.xz"), None),
    ("WhiteSur", "Vince Liuice", "GPL-3.0", pling(1405756, "01-WhiteSur.tar.xz"), None),
    ("Tela circle", "Vince Liuice", "GPL-3.0", pling(1359276, "01-Tela-circle.tar.xz"), None),
    ("Colloid", "Vince Liuice", "GPL-3.0", pling(1661983, "01-Colloid.tar.xz"), None),
    ("Candy", "Eliver Lara", "GPL-3.0", pling(1305251, "candy-icons.tar.xz"), None),
    ("Fluent", "Vince Liuice", "GPL-3.0", pling(1477945, "01-Fluent.tar.xz"), None),
    ("Reversal", "Yeyushengfan258", "GPL-3.0", pling(1340791, "Reversal.tar.xz"), None),
    ("Kora", "bikass", "GPL-3.0", pling(1256209, "kora-2-0-5.tar.gz"), None),
    ("BeautyLine", "Sajjad606", "GPL-3.0", pling(1425426, "BeautyLine.tar.gz"), None),
    ("Gruvbox Plus", "SylEleuth", "GPL-3.0", release("SylEleuth/gruvbox-plus-icon-pack", "v6.7.0", "gruvbox-plus-icon-pack-6.7.0.zip"), None),
    ("Nordzy", "Molasses", "GPL-3.0", release("MolassesLover/Nordzy-icon", "1.8.7", "Nordzy.tar.gz"), None),
    ("Qogir", "Vince Liuice", "GPL-3.0", pling(1296407, "01-Qogir.tar.xz"), None),
    ("Hatter", "Mibea", "GPL-3.0", pling(2146096, "Hatter.zip"), ["Hatter"]),
    ("McMojave circle", "Vince Liuice", "GPL-3.0", pling(1305429, "01-McMojave-circle.tar.xz"), None),
    ("Vimix", "Vince Liuice", "CC-BY-SA-4.0", pling(1273372, "Vimix.tar.xz"), None),
    ("Newaita", "Cybernix", "GPL-3.0", pling(1625931, "Newaita-reborn.tar.gz"), None),
    ("La Capitaine", "Keefer Rourke", "GPL-3.0", github("keeferrourke/la-capitaine-icon-theme", "8370e7c8f1fbbfdb66f08a325a6c1cd8b932afb3"), None),
    ("Flatery", "Cybernix", "CC-BY-NC-SA-3.0", pling(1332404, "Flatery.tar.gz"), None),
    ("MoreWaita", "Paulo", "GPL-3.0", github("somepaulo/MoreWaita", "4cc08e84c77a3ebc5c20026282df93f67b5b44df"), None),
    ("Monochrome", "dirn", "GPL-3.0", pling(2303161, "yet-another-monochrome-icon-set.tar.gz"), None),
    ("Buuf", "Mattahan, nestort", "CC-BY-NC-SA-3.0", pling(1012233, "master.tar.gz"), None),
    ("Chicago95", "Grassmunk", "GPL-3.0", github("grassmunk/Chicago95", "5da19b8b1e2a886ebf6628403023d5fac3acc3ee"), ["Chicago95"]),
    ("BeautyDream", "Sajjad606", "GPL-3.0", pling(2128085, "BeautyDream.tar.gz"), None),
    ("Win11", "Yeyushengfan258", "GPL-3.0", pling(1546069, "Win11.tar.xz"), None),
    ("Infinity Glass", "naruto-uzumaki", "GPL-3.0", pling(2112373, "Infinity-Glass-Icon-Theme-0.4.7.tar.gz"), None),
    ("BeautySolar", "Sajjad606", "GPL-3.0", pling(2037657, "BeautySolar.tar.gz"), None),
    ("Haiku", "Haiku, Inc.", "MIT", pling(2087825, "Haiku-1.2.tar.gz"), None),
    ("Lyra", "Yeyushengfan258", "GPL-3.0", pling(1460991, "lyra.tar.xz"), None),
    ("Zafiro", "zayronXIO", "AGPL-3.0", pling(1209330, "Zafiro-Icons-Dark.tar.xz"), None),
    ("Sours", "tully-t", "GPL-3.0", pling(2214536, "Sours.tar.gz"), None),
    ("We10X", "Yeyushengfan258", "GPL-3.0", pling(1366371, "We10X.tar.xz"), None),
    ("Cupertino", "umayanga", "LGPL-3.0", pling(1102582, "Cupertino.tar.xz"), None),
    ("Technotronic", "dreifacherspass", "CC-BY-SA-4.0", pling(1999292, "cyberpunk-technotronic-icon-theme.v175.tar.xz"), None),
    ("Pure", "mjkim0727", "GPL-3.0", pling(2297060, "Pure.tar.gz"), None),
    ("Uos", "zayronXIO", "CC-BY-SA-4.0", pling(1349376, "Uos-fulldistro-icons.tar.xz"), None),
    ("Inverse", "Yeyushengfan258", "GPL-3.0", pling(1344791, "Inverse.tar.xz"), None),
    ("Bloom", "hendra", "GPL-3.0", pling(1481977, "Bloom.tar.gz"), None),
    ("Win10Sur", "Yeyushengfan258", "GPL-3.0", pling(1440037, "Win10Sur.tar.xz"), None),
    ("Oranchelo", "zayronXIO", "GPL-3.0", pling(1015801, "Oranchelo.tar.xz"), None),
    ("Miya", "Yeyushengfan258", "GPL-3.0", pling(1715694, "Miya.tar.xz"), None),
    ("Catalina", "zayronXIO", "AGPL-3.0", pling(1309810, "Os-Catalina-icons.tar.xz"), None),
    ("Obsidian", "madmaxms", "GPL-3.0", github("madmaxms/iconpack-obsidian", "4cccdd3f2a1ac20bc0beea31ffb7a2ccdc424842"), ["Obsidian"]),
    ("Antu", "Fabian Alexis", "CC-BY-SA-3.0", pling(1188266, "Antu-icons.tar.gz"), None),
    ("Rowaita", "grasey", "GPL-3.0", pling(1877058, "Rowaita-icons-theme.tar.xz"), ["Rowaita", "Rowaita-Default-Dark", "Rowaita-Default-Light"]),
    ("Manasarovar", "tarma", "GPL-3.0", pling(1469971, "manasarovar-2-2-7.tar.gz"), None),
    ("FairyWren", "freshdoctor", "GPL-3.0", pling(2330107, "FairyWren-2617.tar.xz"), None),
    ("Suru++", "Gusbemacbe", "GPL-3.0", github("suru-plus/suru-plus", "09336add7ee79f826e25e0b9dda86313f10ba981"), ["Suru++", "Suru++-Light"]),
    ("McMuse circle", "Yeyushengfan258", "GPL-3.0", pling(1362227, "McMuse-circle.tar.xz"), None),
    ("Oxylite", "mx-2", "GPL-3.0", pling(2055724, "oxylite-icon-theme-v1.3.0.tar.gz"), None),
]


def newest(number, name):
    with urllib.request.urlopen(f"https://api.pling.com/ocs/v1/content/data/{number}?format=json", timeout=30) as answer:
        data = json.load(answer)["data"][0]
    at = next(at for at in range(1, 80) if data.get(f"downloadname{at}") == name)
    return urllib.parse.unquote(data[f"downloadlink{at}"])


def picture(job):
    file, to = job
    if not file:
        subprocess.run(["magick", "-size", f"{SIDE}x{SIDE}", "xc:none", f"PNG32:{to}"], check=True)
    elif file.endswith(".svg"):
        subprocess.run(["rsvg-convert", "-a", "-w", str(SIDE), "-h", str(SIDE), "-o", to, file], check=True)
    else:
        subprocess.run(["magick", file, "-background", "none", "-resize", f"{SIDE}x{SIDE}", f"PNG32:{to}"], check=True)


def draw(shapes, order, path):
    with tempfile.TemporaryDirectory() as work:
        tiles = [str(Path(work) / f"{at:02}.png") for at in range(len(order))]
        for job in zip((shapes.get(shape) for shape in order), tiles):
            picture(job)
        sheet = Path(work) / "sheet.png"
        subprocess.run(["magick", "montage", *tiles, "-background", "none", "-gravity", "center", "-tile", "5x", "-geometry", f"{SIDE}x{SIDE}+0+0", f"PNG32:{sheet}"], check=True)
        subprocess.run(["pngquant", "--force", "--strip", "--speed", "1", "--quality", "0-98", "--output", str(path), str(sheet)], check=True)


def make(pick, folder):
    title, author, licence, source, only = pick
    source = dict(source)
    key, check = title.lower().replace(" ", "-").replace("+", "p"), source.pop("check", None)
    file = folder / f"{key}-{source['name']}"
    with tempfile.TemporaryDirectory(dir=folder) as home:
        sys.path.insert(0, str(HERE.parent))
        import icons
        if not file.exists():
            icons.fetch(source.get("url") or newest(source["pling"], source["name"]), file.with_suffix(".part"))
            file.with_suffix(".part").rename(file)
        if check == "sha256":
            source["sha256"] = icons.file_hash(file)
        elif check:
            icons.unpack(file, Path(home) / "tree" / icons.clean(icons.bare_name(source["name"])))
            source["tree256"] = icons.tree_hash(Path(home) / "tree")
        shutil.rmtree(Path(home) / "tree", ignore_errors=True)
        icons.ICONS = Path(home) / "icons"
        with icons.workspace() as work:
            icons.unpack(file, Path(work) / "out" / icons.clean(icons.bare_name(source["name"])))
            theme = icons.take(Path(work) / "out", {}, only)["themes"][0]
        icons.DATA_HOME, icons.LEGACY = Path(home), Path(home) / "none"
        shapes = icons.look(theme)
        draw(shapes, list(icons.SHOWN), HERE.parent / "previews" / f"{key}.png")
    if only:
        source["only"] = only
    missing = [shape for shape in icons.SHOWN if shape not in shapes]
    print(title, theme, file.stat().st_size >> 20, "MB", *missing, flush=True)
    return {"id": key, "title": title, "author": author, "license": licence, "page": source.pop("page"), "preview": f"{key}.png", "keys": [shape for shape in icons.SHOWN if shape in shapes],
            "variants": [{"title": "", "size": file.stat().st_size >> 10, **source}]}


def main():
    folder = Path(sys.argv[1]).resolve()
    if len(sys.argv) == 3:
        print("\0" + json.dumps(make(PICKS[int(sys.argv[2])], folder)))
        return
    (HERE.parent / "previews").mkdir(exist_ok=True)
    with ThreadPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
        done = list(pool.map(lambda at: subprocess.run([sys.executable, "-I", __file__, str(folder), str(at)], capture_output=True, text=True), range(len(PICKS))))
    for one in done:
        print(one.stdout.partition("\0")[0].strip() or one.stderr[-600:])
    (HERE.parent / "picks.json").write_text(json.dumps([json.loads(one.stdout.partition("\0")[2]) for one in done if one.returncode == 0], indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
