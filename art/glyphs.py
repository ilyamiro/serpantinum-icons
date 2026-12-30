#!/usr/bin/env python3
"""Collects the drawings of the painted designs: art/glyphs.py <Arcticons-Linux checkout> <folder with Material Symbols> <download folder> <folder with the other sources> <Papirus checkout>."""
import collections
import json
import lzma
import os
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/Arcticons-Team/Arcticons/459a0113a626fa22c74929e544ef93844b2dba51/icons/white/"
KINDS = ("apps", "categories", "devices", "mimetypes", "places", "preferences", "status")

MORE = {
    "brave": "brave brave-browser brave-desktop com.brave.Browser",
    "browser": "web-browser internet-web-browser zen zen-browser app.zen_browser.zen qutebrowser org.qutebrowser.qutebrowser helium floorp waterfox epiphany",
    "vivaldi": "vivaldi com.vivaldi.Vivaldi vivaldi-stable", "opera_gx": "opera-gx", "tor_browser": "tor-browser torbrowser",
    "steam_deck": "com.valvesoftware.SteamLink steamdeck", "emacs": "emacs org.gnu.emacs", "jetbrains": "jetbrains-toolbox jetbrains",
    "notion": "notion notion-app", "anki_editor": "anki net.ankiweb.Anki", "todoist": "todoist com.todoist.Todoist",
    "slack": "slack com.slack.Slack", "zoom": "zoom Zoom us.zoom.Zoom", "skype": "skype skypeforlinux com.skype.Client",
    "whatsapp": "whatsapp whatsapp-desktop com.rtosta.zapzap whatsapp-for-linux", "session": "session session-desktop network.loki.Session",
    "docker": "docker docker-desktop", "github": "github github-desktop io.github.shiftey.Desktop", "gitlab": "gitlab",
    "thunderbird": "thunderbird", "proton_vpn": "proton-vpn protonvpn proton-vpn-gtk com.protonvpn.www", "proton_pass": "proton-pass me.proton.Pass",
    "mullvad_vpn": "mullvad-vpn", "tailscale": "tailscale", "wireguard": "wireguard", "tidal": "tidal tidal-hifi com.mastermindzh.tidal-hifi",
    "deezer": "deezer deezer-desktop dev.aunetx.deezer", "youtube_music": "youtube-music com.github.th_ch.youtube_music", "strawberry": "strawberry org.strawberrymusicplayer.strawberry",
    "penpot": "penpot", "roblox": "roblox org.vinegarhq.Vinegar org.vinegarhq.Sober", "retroarch": "retroarch com.libretro.RetroArch org.libretro.RetroArch",
    "transmission": "transmission transmission-gtk com.transmissionbt.Transmission transmission-qt", "deluge": "deluge org.deluge_torrent.deluge",
    "syncthing": "syncthing syncthing-gtk com.github.zocker_160.SyncThingy", "calculator": "accessories-calculator calc", "clock": "clock org.gnome.Clocks",
    "weather": "weather org.gnome.Weather weather-app", "camera": "camera org.gnome.Snapshot cheese org.gnome.Cheese", "notes": "notes accessories-notes org.gnome.Notes",
    "onlyoffice": "onlyoffice onlyoffice-desktopeditors org.onlyoffice.desktopeditors", "claude": "claude claude-desktop com.anthropic.claude", "nvidia": "nvidia",
    "nixos": "nix-snowflake nixos", "arch_linux": "archlinux archlinux-logo", "feishin": "feishin", "jellyfin": "jellyfin com.github.iwalton3.jellyfin-media-player org.jellyfin.JellyfinDesktop",
    "plex": "plex tv.plex.PlexDesktop plex-desktop", "stremio": "stremio com.stremio.Stremio", "anydesk": "anydesk com.anydesk.Anydesk", "teamviewer": "teamviewer TeamViewer com.teamviewer.TeamViewer",
    "rustdesk": "rustdesk com.rustdesk.RustDesk", "parsec": "parsec parsecd com.parsecgaming.parsec", "moonlight": "moonlight com.moonlight_stream.Moonlight",
}
SAME = {
    "utilities-terminal": "kitty com.mitchellh.ghostty org.wezfurlong.wezterm wezterm konsole org.kde.konsole xterm terminator com.raggesilver.BlackBox org.gnome.Ptyxis org.gnome.Console com.system76.CosmicTerm warp dev.warp.Warp terminal",
    "system-file-manager": "thunar org.xfce.thunar pcmanfm pcmanfm-qt caja file-manager system-file-manager folder-manager",
    "discord": "vesktop dev.vencord.Vesktop com.discordapp.Discord discord-canary webcord legcord",
    "visual-studio-code": "code com.visualstudio.code vscode code-oss",
    "applications-games": "lutris net.lutris.Lutris heroic com.heroicgameslauncher.hgl gamehub",
    "preferences-desktop": "systemsettings preferences-system org.gnome.Settings gnome-control-center",
    "firefox": "org.mozilla.firefox", "steam": "com.valvesoftware.Steam", "gimp": "org.gimp.GIMP", "vlc": "org.videolan.VLC", "obs": "com.obsproject.Studio",
}
FOLDERS = {
    "download": "folder-download folder-downloads", "music_note": "folder-music folder-sound folder-sounds folder-audio", "image": "folder-pictures folder-picture folder-images folder-image",
    "photo_camera": "folder-photo folder-photos folder-camera", "movie": "folder-videos folder-video", "description": "folder-documents folder-text folder-txt",
    "home": "user-home folder-home gnome-fs-home", "desktop_windows": "user-desktop folder-desktop desktop", "share": "folder-publicshare folder-public",
    "content_copy": "folder-templates", "star": "folder-favorites folder-important", "bookmark": "folder-bookmark folder-bookmarks user-bookmarks",
    "cloud": "folder-cloud folder-dropbox folder-gdrive folder-onedrive folder-owncloud folder-nextcloud folder-mega folder-sync", "lock": "folder-locked folder-private folder-encrypted folder-vault",
    "code": "folder-code folder-development folder-projects folder-git folder-github folder-gitlab folder-script folder-html", "mail": "folder-mail", "sports_esports": "folder-games folder-game folder-steam",
    "menu_book": "folder-book folder-books folder-library", "schedule": "folder-recent folder-temp", "lan": "folder-remote folder-network folder-saved-search folder-ftp",
    "folder_zip": "folder-tar folder-torrent", "settings": "folder-system folder-root", "language": "folder-www", "contacts": "folder-image-people folder-contacts",
    "": "folder inode-directory folder-open folder-visiting folder-drag-accept folder-new folder-stock folder-activities gtk-directory gnome-fs-directory stock_folder",
}
FILES = {
    "description": "text-x-generic text-plain text-markdown text-x-readme text-x-log text-x-copying text-x-authors text-x-changelog text-x-install text-rtf application-rtf unknown application-octet-stream none text-x-generic-template",
    "article": "x-office-document application-msword application-vnd.oasis.opendocument.text application-vnd.openxmlformats-officedocument.wordprocessingml.document x-office-document-template",
    "table_chart": "x-office-spreadsheet application-vnd.ms-excel application-vnd.oasis.opendocument.spreadsheet application-vnd.openxmlformats-officedocument.spreadsheetml.sheet text-csv text-spreadsheet",
    "slideshow": "x-office-presentation application-vnd.ms-powerpoint application-vnd.oasis.opendocument.presentation application-vnd.openxmlformats-officedocument.presentationml.presentation",
    "image": "image-x-generic image-png image-jpeg image-gif image-svg+xml image-svg+xml-compressed image-webp image-avif image-heif image-jxl image-tiff image-bmp image-x-xcf image-vnd.adobe.photoshop image-x-raw application-vnd.oasis.opendocument.graphics x-office-drawing",
    "music_note": "audio-x-generic audio-mpeg audio-ogg audio-flac audio-x-wav audio-x-opus+ogg audio-x-playlist", "movie": "video-x-generic video-mp4 video-x-matroska video-webm video-quicktime video-ogg",
    "folder_zip": "package-x-generic application-zip application-x-tar application-x-compressed-tar application-x-xz-compressed-tar application-x-zstd-compressed-tar application-x-bzip-compressed-tar application-x-7z-compressed application-x-rar application-vnd.rar application-gzip application-x-xz application-zstd application-x-archive application-x-java-archive application-x-gzip application-x-zip",
    "package_2": "application-vnd.debian.binary-package application-x-deb application-x-rpm application-vnd.flatpak application-vnd.flatpak.ref application-vnd.appimage application-x-alpm-package android-package-archive application-vnd.android.package-archive application-vnd.snap",
    "picture_as_pdf": "application-pdf", "code": "text-x-python text-x-c text-x-csrc text-x-c++ text-x-c++src text-x-chdr text-x-c++hdr text-x-java text-x-go text-rust text-x-lua text-x-ruby text-x-php application-x-php text-x-qml text-javascript application-javascript application-json application-toml application-x-yaml application-yaml text-x-typescript text-x-nix text-x-cmake text-x-makefile text-x-patch text-css application-x-ruby application-x-perl text-x-meson text-x-haskell",
    "language": "text-html application-xhtml+xml text-xml application-xml application-x-mswinurl", "terminal": "text-x-script application-x-shellscript application-x-executable-script",
    "settings": "application-x-executable application-x-sharedlib application-x-desktop application-x-ms-dos-executable application-x-msdownload application-vnd.microsoft.portable-executable text-x-systemd-unit",
    "text_fields": "font-x-generic font-ttf font-otf font-woff font-woff2 application-x-font-ttf application-x-font-otf", "album": "application-x-cd-image application-x-iso9660-appimage application-x-raw-disk-image application-vnd.efi.iso",
    "mail": "message-rfc822 application-mbox", "menu_book": "application-epub+zip application-x-mobipocket-ebook image-vnd.djvu application-vnd.comicbook+zip application-x-cbz application-x-cbr", "calendar_month": "text-calendar x-office-calendar",
    "contacts": "text-vcard x-office-address-book", "database": "application-vnd.sqlite3 application-x-sqlite3 application-sql application-vnd.oasis.opendocument.database x-office-database", "key": "application-pgp-keys application-x-x509-ca-cert application-pgp-encrypted application-pkix-cert application-x-pem-key application-pgp-signature",
}
PREFIXES = (("audio", "music_note"), ("com.github.torikulhabib", "music_note"), ("playlist", "music_note"), ("video", "movie"), ("image", "image"), ("libreoffice-oasis-spreadsheet", "table_chart"), ("libreoffice-spreadsheet", "table_chart"),
            ("libreoffice-oasis-presentation", "slideshow"), ("libreoffice-presentation", "slideshow"), ("libreoffice", "article"), ("gnome-mime-application", "menu_book"), ("application-x-", "menu_book"), ("application-lrf", "menu_book"), ("djvu", "menu_book"))
SOLID = {
    "terminal-window": "utilities-terminal", "folder-simple": "system-file-manager", "gear-six": "preferences-system preferences-desktop org.gnome.Settings", "calculator": "accessories-calculator", "clock": "org.gnome.clocks clock",
    "calendar": "org.gnome.Calendar", "cloud-sun": "weather", "camera": "camera", "notepad": "accessories-text-editor", "note": "notes", "envelope-simple": "evolution internet-mail",
    "map-trifold": "org.gnome.Maps", "game-controller": "applications-games", "music-notes": "multimedia-audio-player rhythmbox", "video": "multimedia-video-player totem", "image": "eog org.gnome.Loupe",
    "globe": "web-browser", "code": "applications-development", "palette": "applications-graphics", "chat-circle-dots": "internet-chat", "wrench": "applications-utilities", "flask": "applications-science",
    "graduation-cap": "applications-education", "briefcase": "applications-office", "headphones": "applications-multimedia", "globe-simple": "applications-internet", 
    "bug": "org.gnome.Logs", "printer": "printer", "users": "contacts org.gnome.Contacts", "microphone": "org.gnome.SoundRecorder", "translate": "org.gnome.Characters", "package": "org.gnome.ArchiveManager",
    "storefront": "org.gnome.Software", "chart-line": "utilities-system-monitor", "book-open": "evince", "key": "seahorse", "magnifying-glass": "system-search", "speaker-high": "multimedia-volume-control",
    "wifi-high": "preferences-system-network", "bluetooth": "bluetooth", "monitor": "preferences-desktop-display", "keyboard": "preferences-desktop-keyboard", "shield-check": "preferences-security",
    "download-simple": "system-software-update", "paint-brush": "preferences-desktop-theme",
}
BRANDS = {
    "firefoxbrowser": "firefox", "googlechrome": "google-chrome chrome", "vlcmediaplayer": "vlc", "obsstudio": "obs com.obsproject.Studio", "libreoffice": "libreoffice-startcenter libreoffice",
    "thunderbird": "thunderbird", "jellyfin": "jellyfin", "epicgames": "epic-games", "kitty": "kitty", "ghostty": "com.mitchellh.ghostty ghostty", "wezterm": "org.wezfurlong.wezterm wezterm",
    "zenbrowser": "zen zen-browser app.zen_browser.zen", "brave": "brave brave-browser com.brave.Browser", "lutris": "lutris net.lutris.Lutris", "heroicgameslauncher": "heroic com.heroicgameslauncher.hgl",
    "neovim": "nvim neovim", "vim": "vim gvim", "gnuemacs": "emacs", "zedindustries": "zed dev.zed.Zed", "vscodium": "vscodium codium com.vscodium.codium", "alacritty": "Alacritty alacritty",
    "audacity": "audacity org.audacityteam.Audacity", "kdenlive": "kdenlive org.kde.kdenlive", "davinciresolve": "DaVinci-Resolve davinci-resolve resolve", "keepassxc": "keepassxc org.keepassxc.KeePassXC",
    "bottles": "com.usebottles.bottles bottles", "protonmail": "proton-mail protonmail-desktop", "element": "element element-desktop im.riot.Riot", "godotengine": "godot org.godotengine.Godot",
    "unrealengine": "unreal-engine", "virtualbox": "virtualbox", "qutebrowser": "qutebrowser org.qutebrowser.qutebrowser", "librewolf": "librewolf io.gitlab.librewolf-community",
    "vivaldi": "vivaldi", "torbrowser": "torbrowser tor-browser", "opera": "opera", "sublimetext": "sublime-text sublime_text", "intellijidea": "intellij-idea idea", "pycharm": "pycharm", "clion": "clion",
    "rider": "rider", "goland": "goland", "androidstudio": "android-studio", "anki": "anki", "zotero": "zotero", "freecad": "freecad org.freecad.FreeCAD", "openscad": "openscad", "darktable": "darktable org.darktable.Darktable",
    "musescore": "musescore org.musescore.MuseScore", "ardour": "ardour", "prismlauncher": "org.prismlauncher.PrismLauncher prismlauncher", "retroarch": "retroarch", "dolphin": "dolphin-emu org.DolphinEmu.dolphin-emu",
}
PLAIN = {"preferences-system": "6b7280", "visual-studio-code": "2f8ee5", "utilities-terminal": "2b2b33", "preferences-desktop": "6b7280", "system-file-manager": "3e7bfa", "web-browser": "12a594"}
FOLDER_ART = {
    "": ("folder-docs", "_folder"), "download": ("folder-download", "folder_download"), "music_note": ("folder-audio", "folder_audio"), "image": ("folder-images", "folder_images"), "photo_camera": ("folder-images", "folder_images"),
    "movie": ("folder-video", "folder_video"), "description": ("folder-docs", "folder_docs"), "home": ("folder-home", "folder_app"), "desktop_windows": ("folder-desktop", "folder_layouts"), "share": ("folder-public", "folder_public"),
    "content_copy": ("folder-template", "folder_templates"), "star": ("folder-favicon", "folder_assets"), "bookmark": ("folder-mappings", "folder_content"), "cloud": ("folder-server", "folder_cloud"), "lock": ("folder-private", "folder_private"),
    "code": ("folder-src", "folder_src"), "mail": ("folder-mail", "folder_messages"), "sports_esports": ("folder-gamemaker", "folder_roblox"), "menu_book": ("folder-bibliography", "folder_docs"), "schedule": ("folder-temp", "folder_temp"),
    "lan": ("folder-connection", "folder_connection"), "folder_zip": ("folder-archive", "folder_packages"), "settings": ("folder-config", "folder_config"), "language": ("folder-global", "folder_locales"), "contacts": ("folder-class", "folder_client"),
}
FILE_ART = {
    "description": ("document", "text"), "article": ("word", "ms-word"), "table_chart": ("table", "ms-excel"), "slideshow": ("powerpoint", "ms-powerpoint"), "image": ("image", "image"), "music_note": ("audio", "audio"),
    "movie": ("video", "video"), "folder_zip": ("zip", "zip"), "package_2": ("android", "zip"), "picture_as_pdf": ("pdf", "pdf"), "code": ("json", "json"), "language": ("html", "html"), "terminal": ("console", "bash"),
    "settings": ("exe", "exe"), "text_fields": ("font", "font"), "album": ("disc", "database"), "mail": ("email", "url"), "menu_book": ("epub", "latex"), "calendar_month": ("todo", "todo"), "contacts": ("contributing", "humans"),
    "database": ("database", "database"), "key": ("certificate", "certificate"),
}
CODE = {
    "text-x-python": ("python", "python"), "text-x-c": ("c", "c"), "text-x-csrc": ("c", "c"), "text-x-c++": ("cpp", "cpp"), "text-x-c++src": ("cpp", "cpp"), "text-x-chdr": ("h", "c-header"), "text-x-c++hdr": ("hpp", "cpp-header"),
    "text-x-java": ("java", "java"), "text-x-go": ("go", "go"), "text-rust": ("rust", "rust"), "text-x-lua": ("lua", "lua"), "text-x-ruby": ("ruby", "ruby"), "application-x-ruby": ("ruby", "ruby"), "text-x-php": ("php", "php"),
    "application-x-php": ("php", "php"), "text-javascript": ("javascript", "javascript"), "application-javascript": ("javascript", "javascript"), "application-toml": ("toml", "toml"), "application-x-yaml": ("yaml", "yaml"),
    "application-yaml": ("yaml", "yaml"), "text-x-typescript": ("typescript", "typescript"), "text-x-nix": ("nix", "nix"), "text-x-cmake": ("cmake", "cmake"), "text-x-makefile": ("makefile", "makefile"), "text-css": ("css", "css"),
    "text-markdown": ("markdown", "markdown"), "text-xml": ("xml", "xml"), "application-xml": ("xml", "xml"), "image-svg+xml": ("svg", "svg"), "text-x-haskell": ("haskell", "haskell"), "text-x-log": ("log", "log"),
}
MOCHA = {
    "cdd6f4": "text", "bac2de": "text", "a6adc8": "text", "9399b2": "dim", "7f849c": "dim", "6c7086": "dim", "f38ba8": "red", "eba0ac": "red", "fab387": "peach", "f9e2af": "yellow", "a6e3a1": "green", "94e2d5": "teal",
    "89dceb": "teal", "74c7ec": "blue", "89b4fa": "blue", "b4befe": "mauve", "cba6f7": "mauve", "f5c2e7": "pink", "f2cdcd": "pink", "f5e0dc": "pink",
}
OLD_COLORS = ("black", "blue", "brown", "cyan", "green", "grey", "magenta", "violet", "yellow")
STANDARD = {"fill": "none", "stroke": "#fff", "stroke-width": "2", "stroke-linecap": "round", "stroke-linejoin": "round"}


def body_of(text):
    text = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<title>.*?</title>", "", text, flags=re.S)
    side = float((re.search(r'viewBox="0 0 ([\d.]+) ', text) or re.search(r'<svg[^>]*\swidth="([\d.]+)', text))[1])
    rules = {}
    for style in re.findall(r"<style[^>]*>(.*?)</style>", text, flags=re.S):
        for names, rule in re.findall(r"([^{}]+)\{([^}]*)\}", style):
            values = {key.strip(): value.strip().removesuffix("px") for key, _, value in (part.partition(":") for part in rule.split(";")) if key.strip()}
            for name in names.split(","):
                rules.setdefault(name.strip().lstrip("."), {}).update(values)
    body = re.search(r"<svg[^>]*>(.*)</svg>", text, flags=re.S)[1]
    body = re.sub(r"<defs>\s*<style.*?</style>\s*</defs>|<style.*?</style>|<defs\s*/>", "", body, flags=re.S)

    def spell(match):
        values = {}
        for name in match[1].split():
            values.update(rules.get(name, {}))
        full = {"fill": "#000", "stroke": "none", "stroke-width": "1", "stroke-linecap": "butt", "stroke-linejoin": "miter", **values}
        if full["stroke"] == "none":
            full = {key: value for key, value in full.items() if not key.startswith("stroke-")}
        return "".join(f' {key}="{value}"' for key, value in full.items() if STANDARD.get(key) != value)

    body = re.sub(r'\s+class="([^"]*)"', spell, body)
    body = re.sub(r'\s+(id|data-name|xmlns[:\w]*)="[^"]*"', "", body)
    body = re.sub(r"#fff(fff)?\b|#FFF(FFF)?\b", "INK", body)
    body = re.sub(r">\s+<", "><", body).strip()
    return body if side == 48 else f'<g transform="scale({48 / side:.4f})">{body}</g>'


def fetch(name, folder):
    path = folder / f"{name}.svg"
    if not path.exists():
        with urllib.request.urlopen(RAW + urllib.parse.quote(path.name), timeout=30) as answer:
            path.write_bytes(answer.read())
    return path.read_text()


def plain(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def shape_of(text):
    text = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<title>.*?</title>|<metadata.*?</metadata>", "", text, flags=re.S)
    head, body = re.search(r"<svg([^>]*)>(.*)</svg>", text, flags=re.S).groups()
    box = re.search(r'viewBox="([-\d.]+)[ ,]+([-\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)"', head)
    left, top, side = (float(box[1]), float(box[2]), max(float(box[3]), float(box[4]))) if box else (0, 0, float(re.search(r'width="([\d.]+)', head)[1]))
    if left or top:
        body = f'<g transform="translate({-left:g} {-top:g})">{body}</g>'
    keep = "".join(f' {key}="{value}"' for key, value in re.findall(r'\b(fill|stroke|stroke-[a-z]+|fill-rule|clip-rule)="([^"]*)"', head))
    return re.sub(r">\s+<", "><", body).strip(), side, keep


def lawnicon(file):
    body, side, _ = shape_of(file.read_text())
    if re.search(r"<(mask|clipPath|defs|use|style)", body):
        return None
    body = re.sub(r'"(#000(000)?|black)"', '"INK"', body)
    body = re.sub(r'\s(stroke-linecap="round"|stroke-linejoin="round")', "", body)
    return f'<g stroke="none" transform="scale({48 / side:.4f})">{body}</g>'


def art(file, tokens=None):
    body, side, keep = shape_of(file.read_text())
    if tokens:
        body = re.sub(r"#([0-9a-fA-F]{6})", lambda match: "@" + tokens[match[1].lower()] + "@" if match[1].lower() in tokens else match[0], body)
    return f'<g transform="scale({64 / side:.4f})"{keep}>{body}</g>'


def recolored(emblem, kind):
    if emblem or kind != "material":
        return None
    body = art(Path(sys.argv[4]) / "vsm/icons/folder-docs.svg")
    return re.match(r"<g[^>]*>", body)[0] + re.sub(r'fill="#\w+"', 'fill="#42a5f5"', re.search(r"<path[^>]*/>", body)[0]) + "</g>"


def known_apps(papirus):
    folder, known = Path(papirus) / "Papirus/64x64/apps", collections.defaultdict(set)
    for file in os.listdir(folder):
        if file.endswith(".svg"):
            real = os.path.basename(os.path.realpath(folder / file))[:-4]
            known[real] |= {file[:-4], real}
    return [names for names in known.values()]


def main():
    source, symbols, downloads, others = (Path(part) for part in sys.argv[1:5])
    downloads.mkdir(exist_ok=True)
    names, bodies = {kind: {} for kind in KINDS}, {}
    for kind in KINDS:
        folder = source / "arcticons-dark/scalable" / kind
        for file in sorted(folder.iterdir()):
            name = file.name.removesuffix(".svg")
            if kind == "places" and name.startswith("folder-") and name.split("-")[1] in OLD_COLORS or name.startswith("inode-") or not file.resolve().is_file():
                continue
            real = file.resolve()
            key = f"{real.parent.name}/{real.name.removesuffix('.svg')}"
            names[kind][name] = key
            if key not in bodies:
                bodies[key] = {"line": body_of(real.read_text())}
    apps = names["apps"]
    for drawing, wanted in MORE.items():
        bodies[f"more/{drawing}"] = {"line": body_of(fetch(drawing, downloads))}
        for name in wanted.split():
            apps.setdefault(name, f"more/{drawing}")
    for name, wanted in SAME.items():
        key = next(names[kind][name] for kind in ("apps", "preferences", "categories") if name in names[kind])
        for other in [name, *wanted.split()]:
            apps.setdefault(other, key)
    lines = {plain(name.strip()[:-4]): name.strip()[:-4] for name in (others.parent / "white.txt").read_text().split("\n") if name.endswith(".svg")}
    lawn = {plain(file.stem): file for file in sorted((others / "lawn/svgs").glob("*.svg"), reverse=True)}
    simple = {plain(file.stem): file.stem for file in (others / "simple/icons").glob("*.svg")}
    colors = {}
    for brand in json.loads((others / "simple/data/simple-icons.json").read_text()):
        slug = brand.get("slug") or plain(brand["title"].replace("+", "plus").replace(".", "dot").replace("&", "and"))
        colors[slug] = brand["hex"]
        if slug in simple:
            simple.setdefault(plain(brand["title"]), slug)
    groups = known_apps(sys.argv[5])
    owned = collections.defaultdict(set)
    for name, key in apps.items():
        owned[key].add(name)
    used = set()
    for group in groups:
        key = next((apps[name] for name in sorted(group) if name in apps), None)
        used.add(key)
        everything = group | owned.get(key, set())
        words = [plain(name) for name in sorted(everything, key=len)] + [plain(name.split(".")[-1]) for name in everything if name.count(".") >= 2]
        words = [word for word in dict.fromkeys(words) if len(word) > 2 and word not in ("client", "desktop", "app", "linux", "studio", "viewer", "main", "launcher", "browser", "editor", "player", "settings")]
        found = {kind: next((where[word] for word in words if word in where), None) for kind, where in (("line", lines), ("bold", lawn), ("brand", simple))}
        if key is None and any(found.values()):
            key = f"known/{sorted(group, key=len)[0]}"
            bodies[key] = {}
        if key is None:
            continue
        if "line" not in bodies[key] and found["line"]:
            bodies[key]["line"] = found["line"]
        if found["bold"] and (body := lawnicon(found["bold"])):
            bodies[key]["bold"] = body
        if found["brand"]:
            bodies[key]["brand"] = found["brand"]
        for name in group:
            if re.fullmatch(r"[\w.+-]+", name) and not re.match(r"(brave|chrome|chromium|msedge|vivaldi)-[a-z]{32}-|appimagekit-|lutris_", name):
                apps.setdefault(name, key)
    shared = {names[kind][name] for wanted in SOLID.values() for name in wanted.split() for kind in KINDS if name in names[kind]} | {"more/browser"}
    for slug, wanted in BRANDS.items():
        if slug not in simple:
            continue
        key = next((apps[name] for name in wanted.split() if name in apps), None)
        if key is not None and "brand" in bodies[key] and key not in shared:
            continue
        if key is None or key in shared:
            key = f"brand/{slug}"
            bodies[key] = {}
        bodies[key]["brand"] = slug
        for name in wanted.split():
            apps[name] = key
    missing = [body["line"] for body in bodies.values() if "line" in body and not body["line"].startswith("<")]
    with ThreadPoolExecutor(12) as pool:
        drawn = dict(zip(missing, pool.map(lambda name: body_of(fetch(name, downloads)), missing)))
    for body in bodies.values():
        if "line" in body and not body["line"].startswith("<"):
            body["line"] = drawn[body["line"]]
        if "brand" in body:
            slug = body["brand"]
            path = re.search(r' d="([^"]+)"', (others / "simple/icons" / f"{slug}.svg").read_text())[1]
            body["brand"] = f'<path stroke="none" fill="INK" transform="translate(7 7) scale(1.4167)" d="{path}"/>'
            body["hex"] = colors.get(slug, "888888").lower()
    done = set()
    for name, hex_color in PLAIN.items():
        body = bodies[next(names[kind][name] for kind in KINDS if name in names[kind])]
        body.pop("brand", None)
        body["hex"] = hex_color
    for solid, wanted in SOLID.items():
        for name in wanted.split():
            for kind in KINDS:
                if name in names[kind] and names[kind][name] not in done:
                    body, side, _ = shape_of((others / "phos/assets/fill" / f"{solid}-fill.svg").read_text())
                    done.add(names[kind][name])
                    if name not in PLAIN:
                        bodies[names[kind][name]].pop("hex", None)
                    bodies[names[kind][name]]["brand"] = f'<g stroke="none" fill="INK" transform="translate(4 4) scale({40 / side:.4f})">{body}</g>'
    folders = {name: emblem for emblem, wanted in FOLDERS.items() for name in wanted.split()}
    folders.update({name: "" for name in names["places"] if name.startswith("folder") and name not in folders})
    files = {name: emblem for emblem, wanted in FILES.items() for name in wanted.split()}
    for name in names["mimetypes"]:
        files.setdefault(name, next((emblem for prefix, emblem in PREFIXES if name.startswith(prefix)), "description"))
    names["mimetypes"]["package-x-generic"] = apps["org.gnome.ArchiveManager"]
    generic = {"image": "image-x-generic", "music_note": "audio-x-generic", "movie": "video-x-generic", "article": "x-office-document", "table_chart": "x-office-spreadsheet", "slideshow": "x-office-presentation",
               "folder_zip": "package-x-generic", "package_2": "package-x-generic"}
    for name in folders:
        names["places"].setdefault(name, names["places"]["folder"])
    for name, emblem in files.items():
        names["mimetypes"].setdefault(name, names["mimetypes"][generic.get(emblem, "text-x-generic")])
    emblems = {emblem for emblem in [*folders.values(), *files.values()] if emblem}
    emblems = {name: re.search(r' d="([^"]+)"', (symbols / f"{name}.svg").read_text())[1] for name in sorted(emblems)}
    sets = {}
    for kind, root, tokens, at in (("material", others / "vsm/icons", None, 0), ("chalk", others / "vsc/icons/mocha", MOCHA, 1)):
        sets[kind] = {
            "folders": {emblem: recolored(emblem, kind) or art(root / f"{pair[at]}.svg", tokens) for emblem, pair in FOLDER_ART.items()},
            "files": {emblem: art(root / f"{pair[at]}.svg", tokens) for emblem, pair in FILE_ART.items()},
            "code": {name: art(root / f"{pair[at]}.svg", tokens) for name, pair in CODE.items() if name in files},
        }
    needed = {key for kind in KINDS for key in names[kind].values()}
    bodies = {key: body for key, body in bodies.items() if key in needed and any(part in body for part in ("line", "bold", "brand"))}
    names = {kind: {name: key for name, key in table.items() if key in bodies} for kind, table in names.items()}
    data = json.dumps({"names": names, "bodies": bodies, "folders": folders, "files": files, "emblems": emblems, **sets}, separators=(",", ":"), sort_keys=True).encode()
    (HERE.parent / "glyphs.json.xz").write_bytes(lzma.compress(data, preset=9))
    print({kind: len(table) for kind, table in names.items()}, len(bodies), {part: sum(part in body for body in bodies.values()) for part in ("line", "bold", "brand")}, len(data), (HERE.parent / "glyphs.json.xz").stat().st_size)


if __name__ == "__main__":
    main()
