#!/usr/bin/env python3
import colorsys
import hashlib
import json
import lzma
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import unicodedata
from functools import lru_cache
from pathlib import Path

HOME = Path.home()
DATA_HOME = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
CONFIG_HOME = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
DATA_DIRS = [part for part in (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":") if part]
LEGACY = HOME / ".icons"
ICONS = DATA_HOME / "icons"
HERE = Path(__file__).resolve().parent
MARK = ".serpantinum-icons.json"
MAX_FILE = 400 * 1024 * 1024
MAX_PICTURE = 16 << 20
MAX_UNPACKED = 1536 * 1024 * 1024
MAX_MEMBERS = 400000
NOT_THEMES = ("default", "hicolor", "locolor")

SHOWN = {
    "browser": "firefox org.mozilla.firefox web-browser internet-web-browser google-chrome chromium",
    "files": "system-file-manager org.gnome.Nautilus org.kde.dolphin file-manager",
    "terminal": "utilities-terminal org.gnome.Terminal terminal",
    "settings": "preferences-system org.gnome.Settings systemsettings preferences-desktop",
    "mail": "thunderbird org.mozilla.Thunderbird internet-mail evolution",
    "music": "spotify com.spotify.Client spotify-client multimedia-audio-player rhythmbox",
    "games": "steam applications-games",
    "chat": "discord com.discordapp.Discord telegram internet-chat",
    "graphics": "gimp org.gimp.GIMP inkscape applications-graphics",
    "code": "visual-studio-code code com.visualstudio.code vscode accessories-text-editor",
    "folder": "folder inode-directory",
    "documents": "folder-documents",
    "downloads": "folder-download folder-downloads",
    "songs": "folder-music",
    "pictures": "folder-pictures folder-images",
    "text": "text-x-generic text-plain",
    "image": "image-x-generic image-png",
    "audio": "audio-x-generic audio-mpeg",
    "video": "video-x-generic video-mp4",
    "archive": "package-x-generic application-zip application-x-archive",
}
SHOWN_SIZE = 64

FOLDER_COLORS = set("""adwaita black blue bluegrey breeze brown carmine cyan darkcyan deeporange green grey gray indigo magenta
    nordic orange palebrown paleorange pink purple red teal violet white yaru yellow custom manjaro nord dracula ubuntu
    light dark amber lime mint gold silver""".split())

FOLDER = "M7 14a5 5 0 0 1 5-5h12.4a5 5 0 0 1 3.4 1.35L31.6 14H52a5 5 0 0 1 5 5v30a5 5 0 0 1-5 5H12a5 5 0 0 1-5-5z"
FRONT = "M7 25a5 5 0 0 1 5-5h40a5 5 0 0 1 5 5v24a5 5 0 0 1-5 5H12a5 5 0 0 1-5-5z"
SHEET = "M13 11a5 5 0 0 1 5-5h20l13 13v34a5 5 0 0 1-5 5H18a5 5 0 0 1-5-5z"
FOLD = "M38 6l13 13H42a4 4 0 0 1-4-4z"
TILE = "M32 4C55 4 60 9 60 32S55 60 32 60 4 55 4 32 9 4 32 4z"
SHINE = "M32 4C55 4 60 9 60 32 44 27 20 27 4 32 4 9 9 4 32 4z"
COOKIE = "M" + "L".join(f"{32 + (26.4 + 1.9 * math.cos(9 * at)) * math.sin(at):.1f} {32 - (26.4 + 1.9 * math.cos(9 * at)) * math.cos(at):.1f}" for at in (math.tau * step / 108 for step in range(108))) + "z"
HUES = ("blue", "red", "peach", "yellow", "green", "teal", "mauve", "pink")
POP = {"blue": "#3e7bfa", "red": "#e5484d", "peach": "#f76b15", "yellow": "#e2a336", "green": "#30a46c", "teal": "#12a594", "mauve": "#8e4ec6", "pink": "#d6409f"}
ARCTICONS = {"author": "Arcticons", "license": "CC-BY-SA-4.0", "page": "https://arcticons.com"}
LAWNICONS = {"author": "Lawnicons, Arcticons", "license": "Apache-2.0, CC-BY-SA-4.0", "page": "https://github.com/LawnchairLauncher/lawnicons"}
SIMPLE = {"author": "Simple Icons, Arcticons", "license": "CC0-1.0, CC-BY-SA-4.0", "page": "https://simpleicons.org"}
DESIGNS = {
    "line": {"title": "Line", "glyphs": ("line", "bold", "brand"), "bare": True, "ink": "line", **ARCTICONS},
    "pop": {"title": "Pop", "glyphs": ("brand", "bold", "line"), "shape": f'<path d="{TILE}" fill="{{own}}"/>', "scale": 0.86, "ink": "onOwn", "art": "material", **SIMPLE},
    "cookie": {"title": "Cookie", "glyphs": ("bold", "line", "brand"), "shape": f'<path d="{COOKIE}" fill="{{tone}}"/>', "scale": 0.8, "ink": "onTone", **LAWNICONS},
    "aurora": {"title": "Aurora", "glyphs": ("bold", "line", "brand"), "bare": True, "ink": "url(#a)", "fixed": True, **LAWNICONS},
    "tile": {"title": "Tile", "glyphs": ("line", "bold", "brand"), "shape": f'<path d="{TILE}" fill="{{paper}}"/>', "scale": 0.92, "ink": "ink", **ARCTICONS},
    "chalk": {"title": "Chalk", "glyphs": ("bold", "line", "brand"), "bare": True, "ink": "hue", "art": "chalk", "fixed": True, "author": "Lawnicons, Catppuccin", "license": "Apache-2.0, MIT", "page": "https://github.com/catppuccin/vscode-icons"},
    "glass": {"title": "Glass", "glyphs": ("bold", "line", "brand"), "shape": f'<path d="{TILE}" fill="{{accent}}" fill-opacity="0.3"/><path d="{SHINE}" fill="#ffffff" fill-opacity="0.1"/>', "scale": 0.84, "ink": "line", "clear": True, **LAWNICONS},
    "card": {"title": "Card", "glyphs": ("brand", "bold", "line"), "shape": f'<path d="{TILE}" fill="{{base}}"/>', "scale": 0.9, "ink": "sign", "look": "card", "fixed": True, **SIMPLE},
    "coin": {"title": "Coin", "glyphs": ("bold", "line", "brand"), "shape": '<circle cx="32" cy="32" r="28.5" fill="{solid}"/>', "scale": 0.76, "ink": "solidInk", **LAWNICONS},
    "blob": {"title": "Blob", "glyphs": ("line", "bold", "brand"), "shape": '<circle cx="39" cy="39" r="20" fill="{accent}" fill-opacity="0.45"/>', "scale": 1.12, "ink": "line", **ARCTICONS},
}
DESIGNS["pop"]["fixed"] = True
DESIGNS["night"] = {**DESIGNS["card"], "title": "Night", "look": "night"}
DESIGNS["pastel"] = {**DESIGNS["card"], "title": "Pastel", "look": "pastel", "glyphs": ("bold", "line", "brand"), "scale": 0.84, **LAWNICONS}
PICTURES = ("emoji", "serenity")
CONTEXTS = {"apps": "Applications", "categories": "Categories", "devices": "Devices", "mimetypes": "MimeTypes",
            "places": "Places", "preferences": "Applications", "status": "Status"}


class Problem(Exception):
    def __init__(self, code, detail=""):
        super().__init__(detail or code)
        self.code = code


def one_line(text):
    return re.sub(r"[\x00-\x1f\x7f]+", " ", str(text)).strip()[:200]


def clean(name, fallback="Icons"):
    name = re.sub(r"-[0-9a-f]{40}$", "", name)
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    name = re.sub(r"[^A-Za-z0-9._+ ()-]+", "-", name).strip("-._ ")[:80]
    return name if name and name.lower() not in NOT_THEMES else fallback


def plain_name(name):
    return bool(name) and "/" not in name and name not in (".", "..")


def write(path, text):
    path = Path(path)
    target = Path(os.path.realpath(path))
    target.parent.mkdir(parents=True, exist_ok=True)
    mode = target.stat().st_mode & 0o777 if target.exists() else 0o644
    handle, temporary = tempfile.mkstemp(dir=target.parent, prefix="." + target.name)
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(text.encode())
        os.chmod(temporary, mode)
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


@lru_cache(maxsize=None)
def read_index(theme):
    sections, section = {}, None
    try:
        text = (Path(theme) / "index.theme").read_text(errors="replace")
    except OSError:
        return sections
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            section = sections.setdefault(line[1:-1], {})
        elif section is not None and "=" in line and not line.startswith("#"):
            key, _, value = line.partition("=")
            section.setdefault(key.strip(), one_line(value) if len(value) < 200 else value.strip())
    return sections


def index_value(theme, key):
    return read_index(str(theme)).get("Icon Theme", {}).get(key, "")


def subfolders(theme):
    head = read_index(str(theme)).get("Icon Theme", {})
    names = [name.strip().strip("/") for key in ("Directories", "ScaledDirectories") for name in head.get(key, "").split(",")]
    return [name for name in dict.fromkeys(names) if name and ".." not in name.split("/") and not name.startswith("/")]


def is_theme(folder):
    return any((Path(folder) / name).is_dir() for name in subfolders(folder))


def folders():
    seen, out = set(), []
    for path in [str(ICONS), str(LEGACY), *(os.path.join(part, "icons") for part in DATA_DIRS)]:
        real = os.path.realpath(path)
        if real not in seen and os.path.isdir(path):
            seen.add(real)
            out.append(Path(path))
    return out


@lru_cache(maxsize=None)
def roots(name):
    if not plain_name(name):
        return ()
    return tuple(folder / name for folder in folders() if (folder / name).is_dir())


def find_theme(name):
    return next((root for root in roots(name) if (root / "index.theme").is_file()), None)


def number(text, fallback):
    return int(text) if text and text.isdigit() else fallback


def distance(section, wanted):
    size = number(section.get("Size"), 48)
    if section.get("Type") == "Scalable":
        low, high = number(section.get("MinSize"), size), number(section.get("MaxSize"), size)
        return 0 if low <= wanted <= high else min(abs(wanted - low), abs(wanted - high)) + 1
    real = size * number(section.get("Scale"), 1)
    return abs(real - wanted) + (1 if real < wanted else 0) if real != wanted else 0


@lru_cache(maxsize=None)
def places_of(name, wanted=SHOWN_SIZE):
    theme = find_theme(name)
    if theme is None:
        return ()
    index = read_index(str(theme))
    wide = [part for part in subfolders(theme) if "symbolic" not in part and part in index]
    wide.sort(key=lambda part: distance(index[part], wanted))
    return tuple(root / part for part in wide for root in roots(name) if (root / part).is_dir())


def inherits(theme):
    return [part.strip() for part in re.split(r"[,;]", index_value(theme, "Inherits")) if plain_name(part.strip())]


@lru_cache(maxsize=None)
def chain(name):
    out, waiting = [], [name]
    while waiting and len(out) < 20:
        one = waiting.pop(0)
        theme = find_theme(one)
        if one in out or theme is None or one in NOT_THEMES:
            continue
        out.append(one)
        waiting = inherits(theme) + waiting
    return tuple(out)


def find_icon(theme, names):
    for one in chain(theme):
        for name in names:
            for folder in places_of(one):
                for kind in ("svg", "png"):
                    file = folder / f"{name}.{kind}"
                    if file.is_file():
                        return str(file)
    return ""


def look(theme):
    shapes = {shape: file for shape, names in SHOWN.items() if (file := find_icon(theme, names.split()))}
    archive = read_svg(shapes.get("archive", ""))
    if "<filter" in archive and "<mask" in archive:
        del shapes["archive"]
    return shapes


def mark_of(theme):
    try:
        data = json.loads((Path(theme) / MARK).read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return None


def same_source(one, other):
    return one is not None and all(one.get(key) == other.get(key) for key in ("from", "variant"))


def command_list():
    found = {}
    for folder in folders():
        try:
            entries = sorted(folder.iterdir())
        except OSError:
            continue
        for theme in entries:
            name = theme.name
            if name in found or name in NOT_THEMES or name.startswith(".") or not is_theme(theme) or index_value(theme, "Hidden").lower() == "true":
                continue
            mark = mark_of(theme)
            if mark and mark.get("made"):
                continue
            shapes = look(name)
            if not shapes:
                continue
            found[name] = {
                "id": name,
                "title": index_value(theme, "Name") or name,
                "shapes": shapes,
                "tint": tintable(shapes),
                "mine": mark is not None and theme.parent.resolve() == ICONS.resolve(),
                "info": mark or {},
            }
    titles = [theme["title"] for theme in found.values()]
    for theme in found.values():
        if titles.count(theme["title"]) > 1:
            theme["title"] = theme["id"]
    return {"themes": sorted(found.values(), key=lambda theme: theme["title"].lower())}


def color(text):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", text or ""):
        raise Problem("failed", f"not a color: {text}")
    return tuple(int(text[at:at + 2], 16) / 255 for at in (1, 3, 5))


def hexed(rgb):
    return "#" + "".join("%02x" % round(min(max(part, 0), 1) * 255) for part in rgb)


def mix(one, other, share):
    return hexed(a + (b - a) * share for a, b in zip(color(one), color(other)))


COLOR = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])|rgb\(\s*[\d.]+%?\s*,\s*[\d.]+%?\s*,\s*[\d.]+%?\s*\)")


def parse(text):
    if text.startswith("#"):
        text = text[1:]
        if len(text) == 3:
            text = "".join(part * 2 for part in text)
        return tuple(int(text[at:at + 2], 16) / 255 for at in (0, 2, 4))
    parts = re.findall(r"([\d.]+)(%?)", text)
    return tuple(min(1, float(value) / (100 if percent else 255)) for value, percent in parts)


def vivid(rgb):
    return max(rgb) - min(rgb)


def apart(one, other):
    away = abs(one - other) % 1
    return min(away, 1 - away)


def read_svg(file):
    try:
        if not str(file).endswith(".svg") or os.path.getsize(file) > 1 << 20:
            return ""
        return Path(file).read_text(errors="replace")
    except OSError:
        return ""


def main_color(file):
    colors = [parse(text) for text in COLOR.findall(read_svg(file))] if file else []
    colors = [rgb for rgb in colors if vivid(rgb) > 0.1]
    if not colors:
        return None
    hues = [colorsys.rgb_to_hls(*rgb)[0] for rgb in colors]
    center = max(hues, key=lambda hue: sum(apart(hue, other) < 0.08 for other in hues))
    near = [rgb for rgb, hue in zip(colors, hues) if apart(hue, center) < 0.1]
    return max(near, key=lambda rgb: (vivid(rgb) * max(rgb), rgb))


def tintable(shapes):
    main = main_color(shapes.get("folder", ""))
    if main is None:
        return False
    others = [main_color(shapes.get(shape, "")) for shape in ("documents", "downloads", "songs", "pictures")]
    hues = [colorsys.rgb_to_hls(*rgb)[0] for rgb in others if rgb]
    return sum(apart(hue, colorsys.rgb_to_hls(*main)[0]) < 0.12 for hue in hues) * 2 >= len(hues)


def recolor(text, main, accent):
    hue, light, full = colorsys.rgb_to_hls(*main)
    new_hue, new_light, new_full = colorsys.rgb_to_hls(*accent)

    def turn(match):
        rgb = parse(match[0])
        own_hue, own_light, own_full = colorsys.rgb_to_hls(*rgb)
        if vivid(rgb) < 0.06 or apart(own_hue, hue) > 0.12:
            return match[0]
        if own_light <= light:
            made = own_light / light * new_light if light else new_light
        else:
            made = 1 - (1 - own_light) / (1 - light) * (1 - new_light) if light < 1 else new_light
        return hexed(colorsys.hls_to_rgb(new_hue, made, min(1, own_full / full * new_full if full else new_full)))

    return COLOR.sub(turn, text)


def is_folder(name):
    parts = re.split(r"[-_]", name)
    if parts[0] == "folder":
        return len(parts) == 1 or parts[1] not in FOLDER_COLORS
    if parts[0] == "user":
        return len(parts) > 1 and parts[1] in ("home", "desktop", "bookmarks") and not (len(parts) > 2 and parts[2] in FOLDER_COLORS)
    return name in ("inode-directory", "gtk-directory", "gnome-fs-directory", "gnome-fs-home", "gnome-folder", "stock_folder", "desktop")


def folder_theme(theme):
    return next((one for one in chain(theme) if find_own(one, "folder")), None)


def find_own(theme, name):
    return any((folder / f"{name}.{kind}").is_file() for folder in places_of(theme) for kind in ("svg", "png"))


def folder_color(theme):
    main = main_color(find_icon(theme, ["folder", "inode-directory"]))
    if main is None:
        raise Problem("no_tint")
    return main


def command_tinted(theme, accent, cache):
    main, cache = folder_color(theme), Path(cache)
    accent = color(accent)
    cache.mkdir(parents=True, exist_ok=True)
    shapes = {}
    for shape in ("folder", "documents", "downloads", "songs", "pictures"):
        file = find_icon(theme, SHOWN[shape].split())
        text = read_svg(file)
        if not text:
            continue
        made = recolor(text, main, accent)
        path = cache / f"{hashlib.sha256(made.encode()).hexdigest()[:20]}.svg"
        if not path.exists():
            write(path, made)
        shapes[shape] = str(path)
    trim_cache(cache, shapes.values(), 60)
    return {"shapes": shapes}


def trim_cache(cache, used, limit):
    files = sorted((path for path in cache.glob("*.svg")), key=lambda path: path.stat().st_mtime_ns)
    for path in files[:-limit]:
        if str(path) not in used:
            path.unlink(missing_ok=True)


def store_theme(name, title, parents, mark, sections, files, links):
    ICONS.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=ICONS, prefix=".new-"))
    try:
        for folder in sections:
            (work / folder).mkdir(parents=True, exist_ok=True)
        for file, text in files.items():
            (work / file).write_bytes(text if isinstance(text, bytes) else text.encode())
        for link, to in links.items():
            os.symlink(to, work / link)
        text = f"[Icon Theme]\nName={one_line(title)}\nComment=Made by Serpantinum\nInherits={','.join(parents)}\nExample=folder\nDirectories={','.join(sections)}\n"
        for folder, section in sections.items():
            text += f"\n[{folder}]\n" + "".join(f"{key}={value}\n" for key, value in section.items())
        (work / "index.theme").write_text(text)
        (work / MARK).write_text(json.dumps(mark))
        os.chmod(work, 0o755)
        swap(work, ICONS / name)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return name


def swap(work, target):
    if target.is_symlink():
        raise Problem("exists", target.name)
    if target.exists():
        old = Path(tempfile.mkdtemp(dir=ICONS, prefix=".old-"))
        os.replace(target, old / "theme")
        try:
            os.replace(work, target)
        except BaseException:
            os.replace(old / "theme", target)
            raise
        finally:
            shutil.rmtree(old, ignore_errors=True)
    else:
        os.replace(work, target)


def made_already(name, mark):
    target = ICONS / name
    if os.path.lexists(target) and mark_of(target) is None:
        raise Problem("exists", name)
    if mark_of(target) != mark:
        return False
    os.utime(target)
    return True


def command_tint(theme, accent):
    if find_theme(theme) is None:
        raise Problem("gone")
    main, source = folder_color(theme), folder_theme(theme)
    base = find_theme(source)
    stamp = f"1|{base}|{(base / 'index.theme').stat().st_mtime_ns}"
    mark = {"made": "tint", "theme": theme, "color": accent, "art": hashlib.sha256(stamp.encode()).hexdigest()[:16]}
    name = f"{clean(theme)}-{accent[1:]}"
    if made_already(name, mark):
        return {"theme": name}
    rgb, index = color(accent), read_index(str(base))
    sections, files, links = {}, {}, {}
    for folder in subfolders(base):
        section = index.get(folder)
        if section is None or "symbolic" in folder or not (section.get("Context", "").lower() == "places" or "places" in folder.split("/")):
            continue
        kept, real_names = {}, {}
        for root in roots(source):
            for entry in sorted((root / folder).iterdir()) if (root / folder).is_dir() else []:
                stem, dot, kind = entry.name.rpartition(".")
                if kind != "svg" or entry.name in kept or entry.name in real_names or not is_folder(stem):
                    continue
                real = os.path.realpath(entry)
                if real in kept.values():
                    real_names[entry.name] = next(one for one, path in kept.items() if path == real)
                elif read_svg(real):
                    kept[entry.name] = real
        if not kept:
            continue
        sections[folder] = section
        files.update({f"{folder}/{one}": recolor(read_svg(path), main, rgb) for one, path in kept.items()})
        links.update({f"{folder}/{one}": to for one, to in real_names.items()})
    if not files:
        raise Problem("no_tint")
    title = index_value(find_theme(theme), "Name") or theme
    parents = list(dict.fromkeys([theme, *inherits(find_theme(theme)), "hicolor"]))
    return {"theme": store_theme(name, title, parents, mark, sections, files, links)}


@lru_cache(maxsize=None)
def glyphs():
    return json.loads(lzma.decompress((HERE / "glyphs.json.xz").read_bytes()))


def art():
    return hashlib.sha256((HERE / "glyphs.json.xz").read_bytes() + Path(__file__).read_bytes()).hexdigest()[:16]


def bright(text):
    red, green, blue = color(text)
    return 0.3 * red + 0.59 * green + 0.11 * blue > 0.5


def palette(colors):
    colors = json.loads(colors)
    out = {key: colors.get(key) for key in ("line", "ink", "paper", "solid", "solidInk", "sheet", "accent", "text", "dim", *HUES)}
    for value in out.values():
        color(value)
    dark = not bright(out["paper"])
    out["tone"] = mix(out["accent"], "#000000", 0.62) if dark else mix(out["accent"], "#ffffff", 0.72)
    out["onTone"] = mix(out["accent"], "#ffffff", 0.45) if dark else mix(out["accent"], "#000000", 0.5)
    return out


def folder_colors(info, colors, name):
    if "look" in info:
        base, sign = looked(info["look"], info_hue(name))
        return {"back": info_hue(name), "front": base, "mark": sign, "sheet": base, "edge": mix(base, "#000000" if bright(base) else "#ffffff", 0.16), "sign": sign, "clear": ""}
    front = colors["tone"] if info["ink"] == "onTone" else colors["accent"]
    sheet = colors["tone"] if info["ink"] == "onTone" else colors["sheet"]
    return {"back": colors["accent"] if info["ink"] == "onTone" else mix(front, "#000000", 0.26), "front": front, "mark": colors["onTone"] if info["ink"] == "onTone" else ("#11111b" if bright(front) else "#ffffff"),
            "sheet": sheet, "edge": mix(sheet, "#000000" if bright(sheet) else "#ffffff", 0.18), "sign": colors["onTone"] if info["ink"] == "onTone" else colors["accent"], "clear": ' fill-opacity="0.55"' if info.get("clear") else ""}


def looked(look, own):
    strength = sum(color(own))
    if look == "night":
        return "#17171c", mix(own, "#ffffff", 0.75) if strength < 0.75 else (mix(own, "#ffffff", 0.2) if strength < 1.2 else own)
    if look == "pastel":
        return mix(own, "#ffffff", 0.74), mix(own, "#000000", 0.35 if strength > 0.75 else 0)
    return "#ffffff", mix(own, "#000000", 0.35) if strength > 1.8 else own


def info_hue(name):
    return list(POP.values())[sum(name.encode()) % len(HUES)]


def own_color(key, body):
    if "hex" not in body:
        return info_hue(key)
    red, green, blue = color("#" + body["hex"])
    return "#26262b" if max(red, green, blue) < 0.16 else "#" + body["hex"]


def nearest(own, colors, key):
    if vivid(color(own)) < 0.12:
        return colors["line"]
    hue = colorsys.rgb_to_hls(*color(own))[0]
    return colors[min(HUES, key=lambda one: apart(colorsys.rgb_to_hls(*color(POP[one]))[0], hue))]


def glyph(body, ink, scale, width):
    left = round(32 - 24 * scale, 2)
    return (f'<g transform="translate({left} {left}) scale({scale})" fill="none" stroke="{ink}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round">{body.replace("INK", ink)}</g>')


def emblem(name, fill, cx, cy, side):
    scale = round(side / 960, 5)
    return f'<path transform="translate({cx - side / 2} {cy + side / 2}) scale({scale})" fill="{fill}" d="{glyphs()["emblems"][name]}"/>'


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{body}</svg>\n'


def draw(design, kind, name, colors):
    info, source = DESIGNS[design], glyphs()
    if info.get("fixed"):
        colors = {**colors, "line": colors["text"]}
    group = {"places": "folders", "mimetypes": "files"}.get(kind)
    drawn = source[group].get(name) if group else None
    if drawn is not None and "art" in info:
        body = source[info["art"]]["code"].get(name) or source[info["art"]][group][drawn]
        return svg(re.sub(r"@(\w+)@", lambda match: colors["line" if match[1] == "text" else match[1]], body))
    if drawn is not None and not info.get("bare"):
        own = folder_colors(info, colors, drawn)
        if group == "folders":
            return svg(f'<path d="{FOLDER}" fill="{own["back"]}"{own["clear"]}/><path d="{FRONT}" fill="{own["front"]}"{own["clear"]}/>' + (emblem(drawn, own["mark"], 32, 37, 23) if drawn else ""))
        return svg(f'<path d="{SHEET}" fill="{own["sheet"]}"/><path d="{FOLD}" fill="{own["edge"]}"/>' + emblem(drawn, own["sign"], 32, 37, 25))
    key = source["names"][kind][name]
    body = source["bodies"][key]
    if kind == "status" or info.get("bare") and "line" in body and drawn is not None:
        order, shape, scale = ("line", "bold", "brand"), "", 1.27
    else:
        order, shape, scale = info["glyphs"], info.get("shape", ""), info.get("scale", 1.27)
    part = next(part for part in order if part in body)
    own = own_color(key, body)
    base, sign = looked(info.get("look"), own)
    ink = {"hue": nearest(own, colors, key), "onOwn": "#1a1a1a" if bright(own) and vivid(color(own)) > 0.5 and own not in POP.values() and sum(color(own)) > 1.95 else "#ffffff",
           "sign": sign}.get(info["ink"]) or colors.get(info["ink"], info["ink"])
    if kind == "status" and info["ink"] != "url(#a)":
        ink = colors["line"]
    out = shape.format(**colors, own=own, base=base) + glyph(body[part], ink, scale, 2 if scale > 1 else 2.3)
    if ink == "url(#a)":
        inner = re.match(r'<g stroke="none"[^>]* transform="scale\(([\d.]+)\)"', body[part])
        side = round(48 / float(inner[1]) if inner else 48)
        out = f'<defs><linearGradient id="a" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{side}" y2="{side}"><stop offset="0" stop-color="{colors["pink"]}"/><stop offset="0.5" stop-color="{colors["mauve"]}"/><stop offset="1" stop-color="{colors["blue"]}"/></linearGradient></defs>' + out
    return svg(out)


def drawn_files(design, colors):
    source = glyphs()
    files, links = {}, {}
    for kind in CONTEXTS:
        first = {}
        group = source.get({"places": "folders", "mimetypes": "files"}.get(kind), {})
        code = source[DESIGNS[design]["art"]]["code"] if "art" in DESIGNS[design] else {}
        for name, key in source["names"][kind].items():
            same = name if name in code else (key if DESIGNS[design].get("bare") and "art" not in DESIGNS[design] else group.get(name, key))
            if same in first:
                links[f"scalable/{kind}/{name}.svg"] = f"{first[same]}.svg"
            else:
                first[same] = name
                files[f"scalable/{kind}/{name}.svg"] = draw(design, kind, name, colors)
    return files, links


def shown_files():
    names, out = glyphs()["names"], {}
    for shape, wanted in SHOWN.items():
        out[shape] = next(((kind, name) for name in wanted.split() for kind in CONTEXTS if name in names[kind]), None)
    return {shape: found for shape, found in out.items() if found}


@lru_cache(maxsize=None)
def pictures(design):
    return json.loads((HERE / "themes" / f"{design}.json").read_text())


def command_designs(cache, colors):
    cache, key = Path(cache), hashlib.sha256(f"{art()}|{colors}".encode()).hexdigest()[:16]
    colors, out, wanted = palette(colors), [], shown_files()
    folder = cache / key
    if not folder.is_dir():
        cache.mkdir(parents=True, exist_ok=True)
        work = Path(tempfile.mkdtemp(dir=cache, prefix=".new-"))
        for design in DESIGNS:
            for shape, (kind, name) in wanted.items():
                (work / f"{design}-{shape}.svg").write_text(draw(design, kind, name, colors))
        try:
            os.replace(work, folder)
        except OSError:
            shutil.rmtree(work, ignore_errors=True)
    for design, info in DESIGNS.items():
        out.append({"id": design, **{part: info[part] for part in ("title", "author", "license", "page")}, "paint": not info.get("fixed"),
                    "shapes": {shape: str(folder / f"{design}-{shape}.svg") for shape in wanted}})
    for design in PICTURES:
        info = pictures(design)
        names = {name: file for table in info["names"].values() for name, file in table.items()}
        shapes = {shape: next((names[name] for name in wanted.split() if name in names), None) for shape, wanted in SHOWN.items()}
        out.append({"id": design, **{part: info[part] for part in ("title", "author", "license", "page")}, "paint": False,
                    "shapes": {shape: str(HERE / "themes" / design / file) for shape, file in shapes.items() if file}})
    for old in cache.iterdir():
        if old.name != key and time.time() - old.stat().st_mtime > 60:
            shutil.rmtree(old, ignore_errors=True)
    return {"designs": out}


def command_paint(design, colors, state):
    if design not in DESIGNS and design not in PICTURES:
        raise Problem("gone")
    parents = [one for one in chain(behind(state)) if not (mark_of(find_theme(one)) or {}).get("made")]
    parents = list(dict.fromkeys([*parents, "Adwaita", "breeze", "hicolor"]))
    if design in PICTURES:
        info = pictures(design)
        mark = {"made": "design", "design": design, "parents": parents, "art": hashlib.sha256((HERE / "themes" / f"{design}.json").read_bytes()).hexdigest()[:16]}
        name = f"Serpantinum-{info['title']}"
        if made_already(name, mark):
            return {"theme": name}
        files, links, first = {}, {}, {}
        for kind, table in info["names"].items():
            for one, file in table.items():
                path = f"{info['size']}/{kind}/{one}.png"
                if (kind, file) in first:
                    links[path] = first[kind, file] + ".png"
                else:
                    first[kind, file] = one
                    files[path] = (HERE / "themes" / design / file).read_bytes()
        size = info["size"]
        sections = {f"{size}/{kind}": {"Context": CONTEXTS[kind], "Size": size, "MinSize": 8, "MaxSize": 512, "Type": "Scalable"} for kind in info["names"]}
        return {"theme": store_theme(name, info["title"], parents, mark, sections, files, links)}
    colors = palette(colors)
    mark = {"made": "design", "design": design, "colors": colors, "parents": parents, "art": art()}
    name = f"Serpantinum-{DESIGNS[design]['title']}-" + hashlib.sha256(json.dumps(colors).encode()).hexdigest()[:8]
    if made_already(name, mark):
        return {"theme": name}
    files, links = drawn_files(design, colors)
    sections = {f"scalable/{kind}": {"Context": context, "Size": 64, "MinSize": 8, "MaxSize": 1024, "Type": "Scalable"} for kind, context in CONTEXTS.items()}
    return {"theme": store_theme(name, DESIGNS[design]["title"], parents, mark, sections, files, links)}


def command_tidy(keep):
    made = [theme for theme in ICONS.iterdir() if theme.name != keep and (mark_of(theme) or {}).get("made")] if ICONS.is_dir() else []
    for left in [*ICONS.glob(".new-*"), *ICONS.glob(".old-*")] if ICONS.is_dir() else []:
        if time.time() - left.stat().st_mtime > 7200:
            shutil.rmtree(left, ignore_errors=True)
    made.sort(key=lambda theme: theme.stat().st_mtime_ns)
    for theme in made[:-1]:
        shutil.rmtree(theme, ignore_errors=True)
    return {}


def behind(state):
    before, now = saved(state), command_current(state)
    names = [before.get("gsettings"), *before.get("files", {}).values()] if now["ours"] else [now["theme"]]
    return next((name for name in names if name and find_theme(name)), "Adwaita")


def parts_of(name):
    parts = [part for part in name.replace("\\", "/").split("/") if part not in ("", ".")]
    return parts if parts and ".." not in parts else []


def useful(name):
    return name.lower().endswith((".svg", ".png", ".theme")) and not name.startswith("._")


def unpack(path, into):
    import zipfile
    import zlib
    try:
        unpack_all(path, into)
    except (EOFError, NotImplementedError, RuntimeError, zipfile.BadZipFile, zlib.error, lzma.LZMAError):
        raise Problem("unknown_file")


def unpack_all(path, into):
    import zipfile
    path, into = Path(path), Path(into)
    into.mkdir(parents=True, exist_ok=True)
    total = count = 0
    links = []

    def place(name, read, size):
        nonlocal total, count
        parts = parts_of(name)
        if not parts or not useful(parts[-1]) or size > MAX_PICTURE:
            return
        total += size
        count += 1
        if total > MAX_UNPACKED or count > MAX_MEMBERS:
            raise Problem("too_big")
        target = into.joinpath(*parts)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(read())
        except (FileExistsError, NotADirectoryError, IsADirectoryError):
            return

    def later(name, to):
        parts = parts_of(name)
        if parts and to and len(to) < 4096 and len(links) < MAX_MEMBERS:
            links.append((into.joinpath(*parts), to))

    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            for member in archive.infolist():
                if member.is_dir() or member.flag_bits & 1:
                    continue
                if member.external_attr >> 28 == 0xA:
                    later(member.filename, archive.read(member).decode(errors="replace") if member.file_size < 4096 else "")
                else:
                    place(member.filename, lambda: archive.read(member), member.file_size)
    else:
        try:
            with tarfile.open(path) as archive:
                for member in archive:
                    if member.issym():
                        later(member.name, member.linkname)
                    elif member.isfile():
                        place(member.name, lambda: archive.extractfile(member).read(), member.size)
                    elif member.islnk():
                        source = parts_of(member.linkname)
                        file = into.joinpath(*source) if source else into
                        if file.is_file():
                            place(member.name, file.read_bytes, file.stat().st_size)
        except tarfile.TarError:
            tool = shutil.which("bsdtar") or shutil.which("7z") or shutil.which("7zz")
            if tool is None or path.suffix.lower() not in (".7z", ".rar"):
                raise Problem("unknown_file")
            if unpacked_size(tool, path) > MAX_UNPACKED:
                raise Problem("too_big")
            arguments = [tool, "-xf", str(path), "-C", str(into)] if tool.endswith("bsdtar") else [tool, "x", "-y", f"-o{into}", str(path)]
            if subprocess.run(arguments, stdin=subprocess.DEVNULL, capture_output=True, timeout=300).returncode != 0:
                raise Problem("unknown_file")
    make_links(into, links)
    drop_strays(into)


def unpacked_size(tool, path):
    tar = tool.endswith("bsdtar")
    told = subprocess.run([tool, "-tvf", str(path)] if tar else [tool, "l", "-slt", str(path)], stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    sizes = re.findall(rb"(?m)^\S+ +\d+ +\S+ +\S+ +(\d+) " if tar else rb"(?m)^Size = (\d+)", told.stdout)
    return sum(map(int, sizes))


class Settled:
    def __init__(self):
        self.known = {}

    def folder(self, path):
        if path not in self.known:
            self.known[path] = os.path.realpath(path)
        return self.known[path]

    def of(self, path):
        for _ in range(20):
            folder, name = os.path.split(path)
            path = os.path.join(self.folder(folder), name)
            if name in ("", ".", "..") or not os.path.islink(path):
                return os.path.realpath(path) if name in ("", ".", "..") else path
            path = os.path.join(self.folder(folder), os.readlink(path))
        return "/"


def make_links(root, links):
    real_root, settled = os.path.realpath(root), Settled()
    for path, to in sorted(links, key=lambda one: len(one[0].parts)):
        if os.path.isabs(to):
            continue
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            parent = settled.folder(str(path.parent))
            if (parent + "/").startswith(real_root + "/") and not os.path.lexists(path):
                os.symlink(to, path)
        except OSError:
            continue


def drop_strays(root):
    real_root = os.path.realpath(root) + "/"
    again = True
    while again:
        again, settled = False, Settled()
        for folder, names, files in os.walk(root):
            for name in [*names, *files]:
                path = os.path.join(folder, name)
                if not os.path.islink(path):
                    continue
                real = settled.of(path)
                if not (real + "/").startswith(real_root) or not os.path.exists(real) or (path + "/").startswith(real + "/"):
                    os.unlink(path)
                    again = True


def themes_in(root):
    found = []
    for folder, names, files in os.walk(root):
        depth = len(Path(folder).relative_to(root).parts)
        names[:] = sorted(name for name in names if not name.startswith((".git", "__MACOSX")))
        if "index.theme" in files and is_theme(folder) and Path(folder).name not in NOT_THEMES:
            found.append(Path(folder))
            names[:] = []
        elif depth > 6:
            names[:] = []
    return found


def reaches(theme, siblings):
    real = {os.path.realpath(path): name for name, path in siblings.items()}
    own, out = os.path.realpath(theme), {name for name in inherits(theme) if name in siblings}
    settled = Settled()
    for folder, names, files in os.walk(theme):
        for name in [*names, *files]:
            path = os.path.join(folder, name)
            if os.path.islink(path):
                target = settled.of(path)
                if not (target + "/").startswith(own + "/"):
                    out |= {other for root, other in real.items() if (target + "/").startswith(root + "/")}
    return sorted(out - {Path(theme).name})


def take(root, info, only=None, first=""):
    themes = themes_in(root)
    if only:
        themes = [theme for theme in themes if theme.name in only]
    if not themes:
        raise Problem("not_icons")
    ready = {}
    for theme in themes:
        name = theme.name if theme.parent != root else index_value(theme, "Name") or theme.name
        if not is_named(name):
            name = index_value(theme, "Name") or name
        name = name if re.fullmatch(r"[\w][\w .+()&'-]{0,79}", name) and name == clean(name, name) else clean(name)
        if name not in ready:
            ready[name] = theme
    main = first if first in ready else min(ready, key=lambda name: (bool(re.search(r"(?i)dark|light|panel|symbolic", name)), len(name), name))
    needs = {name: reaches(theme, {theme.name: theme for theme in ready.values()}) for name, theme in ready.items()}
    renamed = {theme.name: name for name, theme in ready.items()}
    for name in ready:
        target = ICONS / name
        if os.path.lexists(target) and mark_of(target) is None and name == main:
            raise Problem("exists", name)
    done = []
    for name, theme in ready.items():
        target = ICONS / name
        if os.path.lexists(target) and mark_of(target) is None:
            continue
        mark = {**info, "needs": [renamed[one] for one in needs[name]], "main": name == main}
        (theme / MARK).unlink(missing_ok=True)
        (theme / MARK).write_text(json.dumps(mark))
        os.chmod(theme, 0o755)
        swap(theme, target)
        done.append(name)
    for cached in (read_index, roots, places_of, chain):
        cached.cache_clear()
    return {"themes": sorted(done, key=lambda name: (name != main, name.lower()))}


def is_named(name):
    return not re.search(r"(?i)^(icons?|theme|src|dist|master|main|out)$|-(master|main|[0-9a-f]{40})$", name)


def workspace():
    ICONS.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=ICONS, prefix=".new-", ignore_cleanup_errors=True)


def bare_name(name):
    return re.sub(r"(?i)\.(tar\.\w+|\w+)$", "", name)


def command_import(path):
    path = Path(path).expanduser()
    if path.name == "index.theme":
        path = path.parent
    info = {"from": "file:" + path.name}
    if path.is_dir():
        if not themes_in(path):
            raise Problem("not_icons")
        with workspace() as work:
            wanted, root = [path], Path(work) / "out"
            siblings = {one.name: one for one in path.parent.iterdir() if one.is_dir() and (one / "index.theme").is_file()} if is_theme(path) else {}
            for one in wanted:
                wanted += [siblings[name] for name in reaches(one, siblings) if siblings[name] not in wanted]
            size = 0
            for one in wanted:
                for folder, _, files in os.walk(one):
                    size += sum(os.lstat(os.path.join(folder, file)).st_size for file in files)
                    if size > MAX_UNPACKED:
                        raise Problem("too_big")
            for one in wanted:
                shutil.copytree(one, root / one.name, symlinks=True, ignore=lambda folder, names: [name for name in names if not os.path.islink(os.path.join(folder, name))
                                                                                                    and not os.path.isdir(os.path.join(folder, name)) and not useful(name)])
            drop_strays(root)
            return take(root, info, first=clean(path.name))
    if not path.is_file():
        raise Problem("gone")
    if path.stat().st_size > MAX_FILE:
        raise Problem("too_big")
    with workspace() as work:
        root = Path(work) / "out"
        unpack(path, root / clean(bare_name(path.name)))
        return take(root, info)


def fetch(url, path):
    import http.client
    import urllib.parse
    import urllib.request

    class Secure(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, request, answer, code, message, headers, address):
            if not address.startswith("https://"):
                raise Problem("failed", "only https")
            return super().redirect_request(request, answer, code, message, headers, address)

    if not url.startswith("https://"):
        raise Problem("failed", "only https")
    request = urllib.request.Request(urllib.parse.quote(url, safe="/:?&=%#+,;@~!$'()*"), headers={"User-Agent": "serpantinum-icons"})
    try:
        with urllib.request.build_opener(Secure).open(request, timeout=30) as answer, open(path, "wb") as out:
            size = told = 0
            wanted = answer.headers.get("Content-Length") or ""
            wanted = int(wanted) if wanted.isdigit() else 0
            while part := answer.read(1 << 18):
                size += len(part)
                if size > MAX_FILE:
                    raise Problem("too_big")
                out.write(part)
                if wanted and size * 100 // wanted > told:
                    told = size * 100 // wanted
                    print(json.dumps({"progress": told}), flush=True)
            if wanted and wanted != size:
                raise Problem("offline", "cut off")
    except (OSError, ValueError, http.client.HTTPException) as error:
        raise Problem("offline", str(error))


def file_hash(path, kind="sha256"):
    with open(path, "rb") as file:
        return hashlib.file_digest(file, kind).hexdigest()


def tree_hash(root):
    digest = hashlib.sha256()
    for folder, names, files in os.walk(root):
        names.sort()
        for name in sorted([*files, *(name for name in names if os.path.islink(os.path.join(folder, name)))]):
            path = os.path.join(folder, name)
            digest.update(os.path.relpath(path, root).encode() + b"\0")
            digest.update(b"L" + os.readlink(path).encode() if os.path.islink(path) else b"F" + hashlib.sha256(Path(path).read_bytes()).digest())
    return digest.hexdigest()


def command_get(request):
    request = json.loads(request)
    with workspace() as work:
        name = Path(request.get("name") or "download.zip").name
        file = Path(work) / ("download" + Path(name).suffix)
        if "url" not in request:
            raise Problem("offline", "no link")
        fetch(request["url"], file)
        if request.get("sha256") and file_hash(file) != request["sha256"] or request.get("md5") and file_hash(file, "md5") != request["md5"]:
            raise Problem("changed")
        root = Path(work) / "out"
        unpack(file, root / clean(bare_name(name)))
        if request.get("tree256") and tree_hash(root) != request["tree256"]:
            raise Problem("changed")
        return take(root, request["info"], request.get("only"), request.get("first", ""))


def command_remove(*names):
    ours = {one.name: mark for one in ICONS.iterdir() if not one.is_symlink() and (mark := mark_of(one)) is not None and not mark.get("made")} if ICONS.is_dir() else {}
    going = [name for name in names if name in ours]
    if not going:
        raise Problem("gone")
    for name in going:
        going += [other for other, mark in ours.items() if name in mark.get("needs", []) and other not in going]
    used = {name for theme in themes_now() for name in chain(theme)}
    used |= {need for name in used for need in ours.get(name, {}).get("needs", [])}
    if used & set(going):
        raise Problem("in_use")
    for name in going:
        shutil.rmtree(ICONS / name)
    return {}


def run(*arguments, timeout=10):
    if shutil.which(arguments[0]) is None:
        return None
    try:
        return subprocess.run(arguments, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None


def gsettings():
    done = run("gsettings", "get", "org.gnome.desktop.interface", "icon-theme")
    return done.stdout.strip().strip("'") if done and done.returncode == 0 else None


def places_to_set():
    out = [(CONFIG_HOME / f"gtk-{version}/settings.ini", "Settings", "gtk-icon-theme-name", False) for version in ("3.0", "4.0")]
    platform = os.environ.get("QT_QPA_PLATFORMTHEME", "")
    out += [(CONFIG_HOME / f"{name}/{name}.conf", "Appearance", "icon_theme", name in platform) for name in ("qt6ct", "qt5ct")]
    return out + [(CONFIG_HOME / "kdeglobals", "Icons", "Theme", False)]


def ini_get(path, section, key):
    inside = False
    try:
        for line in path.read_text(errors="replace").splitlines():
            line = line.strip()
            if line.startswith("["):
                inside = line == f"[{section}]"
            elif inside and line.partition("=")[0].strip() == key:
                return line.partition("=")[2].strip()
    except OSError:
        pass
    return None


def ini_set(path, section, key, value):
    text = path.read_text() if path.exists() else ""
    lines = text.splitlines()
    head = next((at for at, line in enumerate(lines) if line.strip() == f"[{section}]"), None)
    if head is None:
        if value is None:
            return
        lines += ([""] if lines and lines[-1].strip() else []) + [f"[{section}]"]
        head = len(lines) - 1
    end = next((at for at in range(head + 1, len(lines)) if lines[at].strip().startswith("[")), len(lines))
    at = next((at for at in range(head + 1, end) if lines[at].partition("=")[0].strip() == key), None)
    if at is not None and value is None:
        del lines[at]
    elif at is not None:
        lines[at] = f"{key}={value}"
    elif value is not None:
        lines.insert(head + 1, f"{key}={value}")
    new = "\n".join(lines) + "\n"
    if new != text:
        write(path, new)


def saved(state):
    try:
        before = json.loads(Path(state).read_text())
        return before if isinstance(before, dict) else {}
    except (OSError, ValueError):
        return {}


def remember(state, theme):
    if command_current(state)["ours"]:
        write(state, json.dumps({**saved(state), "applied": theme}, indent=1))
        return
    files = {str(path): ini_get(path, section, key) if path.exists() else "" for path, section, key, _ in places_to_set()}
    write(state, json.dumps({"applied": theme, "gsettings": gsettings(), "files": files, "missing": [path for path in files if not Path(path).exists()]}, indent=1))


def tell_kde():
    run("dbus-send", "--session", "--type=signal", "/KIconLoader", "org.kde.KIconLoader.iconChanged", "int32:0", timeout=3)


def command_apply(theme, state):
    if find_theme(theme) is None:
        raise Problem("gone")
    state = Path(state)
    remember(state, theme)
    done = run("gsettings", "set", "org.gnome.desktop.interface", "icon-theme", theme)
    reached = done is not None and done.returncode == 0 and gsettings() == theme
    write(state, json.dumps({**saved(state), "reached": reached}, indent=1))
    skipped = []
    for path, section, key, needed in places_to_set():
        try:
            if path.exists() or needed or section == "Settings" and not reached:
                ini_set(path, section, key, theme)
        except (OSError, UnicodeDecodeError):
            if section != "Settings" or not reached:
                skipped.append(str(path))
    tell_kde()
    return {"skipped": skipped, "shell": os.environ.get("QT_QPA_PLATFORMTHEME", "") in ("qt6ct", "qt5ct", "gtk3")}


def command_reset(state):
    state = Path(state)
    if not state.exists():
        return {}
    before = json.loads(state.read_text())
    skipped = []
    for path, section, key, _ in places_to_set():
        try:
            if not path.exists():
                continue
            if str(path) in before["missing"]:
                ini_set(path, section, key, None)
                if path.read_text().strip() == f"[{section}]":
                    path.unlink()
            elif str(path) in before["files"]:
                ini_set(path, section, key, before["files"][str(path)])
        except (OSError, UnicodeDecodeError):
            if section != "Settings":
                skipped.append(str(path))
    if before["gsettings"] is not None:
        run("gsettings", "set", "org.gnome.desktop.interface", "icon-theme", before["gsettings"])
    tell_kde()
    state.unlink()
    for theme in ICONS.iterdir() if ICONS.is_dir() else []:
        if (mark_of(theme) or {}).get("made"):
            shutil.rmtree(theme, ignore_errors=True)
    return {"skipped": skipped, "theme": next(iter(themes_now()), ""), "shell": shell_theme()}


def shell_theme():
    platform = os.environ.get("QT_QPA_PLATFORMTHEME", "")
    if platform == "gtk3":
        return gsettings() or ""
    return next((ini_get(path, section, key) or "" for path, section, key, needed in places_to_set() if needed), "")


def themes_now(reached=True):
    names = [gsettings() if reached else "", *(ini_get(path, section, key) for path, section, key, _ in places_to_set())]
    return [name for name in names if name]


def command_current(state):
    before = saved(state)
    theme = next(iter(themes_now(before.get("reached", True))), "")
    mark = mark_of(ICONS / theme) or {} if theme else {}
    return {"theme": theme, "base": mark.get("theme", theme), "ours": theme != "" and before.get("applied") == theme}


COMMANDS = {
    "list": command_list, "designs": command_designs, "tinted": command_tinted, "tint": command_tint, "paint": command_paint,
    "tidy": command_tidy, "import": command_import, "get": command_get, "remove": command_remove, "apply": command_apply,
    "reset": command_reset, "current": command_current,
}


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    try:
        result = COMMANDS[sys.argv[1]](*sys.argv[2:])
    except Problem as problem:
        result = {"error": problem.code, "detail": str(problem)}
    except (KeyError, IndexError, TypeError, ValueError, OSError, RuntimeError, EOFError, lzma.LZMAError, subprocess.SubprocessError) as problem:
        result = {"error": "failed", "detail": f"{type(problem).__name__}: {problem}"}
    print(json.dumps(result))
    return 1 if "error" in result else 0


if __name__ == "__main__":
    sys.exit(main())
