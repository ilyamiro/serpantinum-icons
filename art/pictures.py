#!/usr/bin/env python3
"""Converts the designs made of pictures: art/pictures.py <fluentui-emoji list> <SerenityOS checkout> <download folder>. Needs magick and pngquant."""
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path



HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from glyphs import FILES, FOLDERS
APPS = {
    "Fox": "firefox org.mozilla.firefox", "Globe with meridians": "web-browser internet-web-browser google-chrome chromium chromium-browser com.google.Chrome epiphany org.gnome.Epiphany applications-internet microsoft-edge",
    "Lion": "brave brave-browser com.brave.Browser", "Wolf": "librewolf io.gitlab.librewolf-community", "Musical score": "vivaldi", "Onion": "torbrowser tor-browser", "Red circle": "opera",
    "Yin yang": "zen zen-browser app.zen_browser.zen", "File cabinet": "system-file-manager org.gnome.Nautilus org.kde.dolphin thunar org.xfce.thunar nemo pcmanfm caja file-manager",
    "Laptop": "utilities-terminal org.gnome.Terminal org.gnome.Console konsole org.kde.konsole foot Alacritty xterm org.gnome.Ptyxis terminator org.wezfurlong.wezterm", "Cat": "kitty", "Ghost": "com.mitchellh.ghostty ghostty",
    "Gear": "preferences-system org.gnome.Settings systemsettings preferences-desktop gnome-control-center", "Envelope": "internet-mail evolution org.gnome.Evolution org.gnome.Geary geary kmail mailspring", "Dove": "thunderbird org.mozilla.Thunderbird",
    "Headphone": "spotify com.spotify.Client spotify-client", "Musical note": "multimedia-audio-player rhythmbox org.gnome.Music org.kde.elisa elisa strawberry audacious", "Video game": "steam com.valvesoftware.Steam applications-games",
    "Joystick": "lutris net.lutris.Lutris retroarch com.heroicgameslauncher.hgl heroic", "Pick": "minecraft minecraft-launcher org.prismlauncher.PrismLauncher", "Speech balloon": "discord com.discordapp.Discord vesktop dev.vencord.Vesktop internet-chat",
    "Airplane": "telegram org.telegram.desktop telegram-desktop", "Telephone receiver": "whatsapp signal org.signal.Signal signal-desktop skype", "Artist palette": "applications-graphics krita org.kde.krita", "Paintbrush": "gimp org.gimp.GIMP",
    "Black nib": "inkscape org.inkscape.Inkscape", "Teapot": "blender org.blender.Blender", "Robot": "godot org.godotengine.Godot", "Floppy disk": "gparted org.gnome.DiskUtility gnome-disks media-floppy", "Dvd": "media-optical brasero k3b",
    "Puzzle piece": "visual-studio-code code com.visualstudio.code vscode vscodium codium com.vscodium.codium", "Hammer and wrench": "applications-development applications-utilities", "Bookmark tabs": "libreoffice-startcenter libreoffice",
    "Memo": "accessories-text-editor org.gnome.TextEditor org.kde.kate gedit mousepad libreoffice-writer obsidian md.obsidian.Obsidian", "Bar chart": "libreoffice-calc utilities-system-monitor org.gnome.SystemMonitor btop htop", "Chart increasing": "libreoffice-impress",
    "Abacus": "accessories-calculator org.gnome.Calculator kcalc", "Calendar": "org.gnome.Calendar x-office-calendar korganizer", "Alarm clock": "org.gnome.clocks org.gnome.Clocks preferences-system-time", "Sun behind cloud": "org.gnome.Weather weather",
    "World map": "org.gnome.Maps marble", "Camera": "org.gnome.Snapshot cheese camera-photo camera", "Camera with flash": "applets-screenshooter org.gnome.Screenshot flameshot org.flameshot.Flameshot org.kde.spectacle",
    "Framed picture": "eog org.gnome.Loupe org.gnome.eog gwenview org.kde.gwenview", "Construction": "vlc org.videolan.VLC", "Popcorn": "mpv multimedia-video-player totem org.gnome.Totem io.github.celluloid_player.Celluloid", "Film projector": "obs com.obsproject.Studio",
    "Movie camera": "kdenlive org.kde.kdenlive camera-web camera-video", "Studio microphone": "audacity org.audacityteam.Audacity audio-input-microphone org.gnome.SoundRecorder", "Control knobs": "multimedia-volume-control pavucontrol org.pulseaudio.pavucontrol com.github.wwmm.easyeffects",
    "Books": "org.gnome.Evince evince calibre-gui calibre okular org.kde.okular", "Shopping bags": "org.gnome.Software system-software-install plasmadiscover", "Counterclockwise arrows button": "system-software-update", "Magnifying glass tilted left": "system-search",
    "Key": "org.gnome.seahorse.Application seahorse dialog-password", "Locked with key": "keepassxc org.keepassxc.KeePassXC bitwarden com.bitwarden.desktop", "Inbox tray": "qbittorrent org.qbittorrent.qBittorrent transmission deluge com.transmissionbt.Transmission de.haeckerfelix.Fragments",
    "Package": "org.gnome.FileRoller file-roller ark org.kde.ark", "Wastebasket": "user-trash user-trash-full", "Printer": "printer", "Desktop computer": "video-display preferences-desktop-display computer virt-manager", "Keyboard": "input-keyboard preferences-desktop-keyboard",
    "Computer mouse": "input-mouse preferences-desktop-mouse", "Battery": "battery", "Antenna bars": "network-wireless preferences-system-network", "Satellite antenna": "preferences-system-bluetooth bluetooth", "Mobile phone": "phone org.gnome.Phone",
    "Bust in silhouette": "system-users preferences-system-users", "Busts in silhouette": "org.gnome.Contacts", "Shield": "preferences-security security-high", "Bug": "org.gnome.Logs", "Test tube": "applications-science", "Graduation cap": "applications-education", "Briefcase": "applications-office",
    "Clapper board": "applications-multimedia", "Hammer": "applications-system applications-engineering", "Balance scale": "org.gnome.Characters", "Spouting whale": "docker docker-desktop", "Octopus": "github github-desktop io.github.shiftey.Desktop", "Snowflake": "nix-snowflake",
    "Warning": "dialog-warning", "Information": "dialog-information", "Cross mark": "dialog-error", "Red question mark": "dialog-question help-browser", "Card file box": "drive-harddisk", "Computer disk": "drive-harddisk-solidstate drive-removable-media",
}
EMOJI_FOLDERS = {
    "download": "Inbox tray", "music_note": "Musical note", "image": "Framed picture", "photo_camera": "Camera", "movie": "Clapper board", "description": "Page facing up", "home": "House", "desktop_windows": "Desktop computer", "share": "Busts in silhouette",
    "content_copy": "Clipboard", "star": "Star", "bookmark": "Bookmark", "cloud": "Cloud", "lock": "Locked", "code": "Laptop", "mail": "Envelope", "sports_esports": "Video game", "menu_book": "Books", "schedule": "Alarm clock", "lan": "Globe with meridians",
    "folder_zip": "Package", "settings": "Gear", "language": "Globe with meridians", "contacts": "Bust in silhouette",
}
EMOJI_FILES = {
    "description": "Page facing up", "article": "Page with curl", "table_chart": "Bar chart", "slideshow": "Chart increasing", "image": "Framed picture", "music_note": "Musical notes", "movie": "Clapper board", "folder_zip": "Package", "package_2": "Wrapped gift",
    "picture_as_pdf": "Closed book", "code": "Puzzle piece", "language": "Globe with meridians", "terminal": "Laptop", "settings": "Gear", "text_fields": "Input latin letters", "album": "Dvd", "mail": "Envelope", "menu_book": "Open book", "calendar_month": "Calendar",
    "contacts": "Card index", "database": "Card file box", "key": "Key",
}
SERENITY_APPS = {
    "app-browser": "web-browser internet-web-browser firefox org.mozilla.firefox google-chrome chromium brave brave-browser epiphany applications-internet zen librewolf", "app-file-manager": "system-file-manager org.gnome.Nautilus org.kde.dolphin thunar nemo pcmanfm caja",
    "app-terminal": "utilities-terminal org.gnome.Terminal org.gnome.Console konsole org.kde.konsole kitty foot Alacritty com.mitchellh.ghostty xterm org.gnome.Ptyxis org.wezfurlong.wezterm", "app-settings": "preferences-system org.gnome.Settings systemsettings preferences-desktop gnome-control-center",
    "app-mail": "internet-mail thunderbird org.mozilla.Thunderbird evolution geary org.gnome.Geary kmail", "app-text-editor": "accessories-text-editor org.gnome.TextEditor org.kde.kate gedit mousepad obsidian", "app-calculator": "accessories-calculator org.gnome.Calculator kcalc",
    "app-calendar": "org.gnome.Calendar x-office-calendar", "app-analog-clock": "org.gnome.clocks org.gnome.Clocks preferences-system-time", "app-sound-player": "multimedia-audio-player spotify com.spotify.Client spotify-client rhythmbox org.gnome.Music elisa strawberry",
    "app-video-player": "multimedia-video-player vlc org.videolan.VLC mpv totem org.gnome.Totem", "app-pixel-paint": "applications-graphics gimp org.gimp.GIMP krita org.kde.krita", "app-image-viewer": "eog org.gnome.Loupe org.gnome.eog gwenview", "app-font-editor": "org.gnome.font-viewer inkscape org.inkscape.Inkscape",
    "app-hack-studio": "applications-development visual-studio-code code com.visualstudio.code vscode vscodium", "games": "applications-games steam com.valvesoftware.Steam lutris net.lutris.Lutris com.heroicgameslauncher.hgl", "app-spreadsheet": "libreoffice-calc", "app-presenter": "libreoffice-impress",
    "app-welcome": "libreoffice-writer libreoffice-startcenter", "app-pdf-viewer": "evince org.gnome.Evince okular org.kde.okular", "app-system-monitor": "utilities-system-monitor org.gnome.SystemMonitor btop htop", "app-screenshot": "applets-screenshooter org.gnome.Screenshot flameshot org.kde.spectacle",
    "app-weather": "org.gnome.Weather weather", "app-maps": "org.gnome.Maps", "app-partition-editor": "gparted org.gnome.DiskUtility gnome-disks", "app-display-settings": "video-display preferences-desktop-display computer", "app-keyboard-settings": "input-keyboard preferences-desktop-keyboard",
    "app-mouse": "input-mouse preferences-desktop-mouse", "app-user-settings": "system-users preferences-system-users org.gnome.Contacts", "app-theme-editor": "preferences-desktop-theme", "app-3d-file-viewer": "blender org.blender.Blender", "app-piano": "audacity org.audacityteam.Audacity com.github.wwmm.easyeffects",
    "app-character-map": "org.gnome.Characters", "app-help": "help-browser dialog-question", "app-assistant": "system-search", "app-escalator": "preferences-security security-high", "app-chess": "gnome-chess", "app-solitaire": "sol gnome-sol org.gnome.Solitaire", "app-minesweeper": "org.gnome.Mines gnome-mines",
    "app-snake": "org.gnome.Nibbles", "app-2048": "org.gnome.TwentyFortyEight", "ladyball": "internet-chat discord com.discordapp.Discord vesktop dev.vencord.Vesktop", "app-catdog": "github io.github.shiftey.Desktop", "app-sql-studio": "sqlitebrowser dbeaver", "app-hex-editor": "org.gnome.GHex okteta",
    "app-magnifier": "accessories-magnifier", "hard-disk": "drive-harddisk drive-harddisk-solidstate", "network": "network-wired preferences-system-network network-workgroup", "recycle-bin": "user-trash user-trash-full", "msgbox-warning": "dialog-warning", "msgbox-information": "dialog-information", "msgbox-error": "dialog-error",
    "key": "org.gnome.seahorse.Application dialog-password keepassxc org.keepassxc.KeePassXC bitwarden", "downloads": "qbittorrent org.qbittorrent.qBittorrent transmission system-software-update", "app-widget-gallery": "org.gnome.Software system-software-install plasmadiscover", "filetype-archive": "org.gnome.FileRoller file-roller ark",
    "app-screensaver": "preferences-desktop-screensaver", "color-chooser": "preferences-desktop-color", "app-run": "applications-utilities applications-system", "app-brickgame": "retroarch", "app-spider": "minecraft org.prismlauncher.PrismLauncher", "app-libgfx-demo": "applications-multimedia obs com.obsproject.Studio kdenlive",
}
SERENITY_FOLDERS = {"download": "downloads", "home": "home-directory", "desktop_windows": "desktop", "code": "git-directory"}
SERENITY_FILES = {
    "description": "filetype-text", "article": "filetype-text", "table_chart": "filetype-spreadsheet", "slideshow": "filetype-presenter", "image": "filetype-image", "music_note": "filetype-sound", "movie": "filetype-video", "folder_zip": "filetype-archive", "package_2": "filetype-archive",
    "picture_as_pdf": "filetype-pdf", "code": "filetype-json", "language": "filetype-html", "terminal": "filetype-shell", "settings": "filetype-executable", "text_fields": "filetype-font", "album": "filetype-library", "mail": "filetype-html", "menu_book": "filetype-pdf", "calendar_month": "filetype-calendar",
    "contacts": "filetype-form", "database": "filetype-db", "key": "certificate",
}
SERENITY_CODE = {
    "text-x-python": "python", "text-x-csrc": "c", "text-x-c++src": "cplusplus", "text-x-chdr": "header", "text-x-c++hdr": "header", "text-x-java": "java", "text-x-ruby": "ruby", "text-x-php": "php", "text-javascript": "javascript", "application-javascript": "javascript", "text-css": "css",
    "text-markdown": "markdown", "text-x-cmake": "cmake", "application-sql": "sql",
}
PLACES = ("user-trash", "user-trash-full", "network-workgroup")
DEVICES = ("drive-", "input-", "printer", "battery", "video-display", "computer", "media-", "camera-", "audio-", "network-w", "phone")


def kind_of(name):
    if name in PLACES:
        return "places"
    if name.startswith("applications-"):
        return "categories"
    if name.startswith(("dialog-", "security-")):
        return "status"
    return "devices" if name.startswith(DEVICES) else "apps"


def magick(*arguments):
    subprocess.run(["magick", *map(str, arguments)], check=True)


def finish(picture, to):
    subprocess.run(["pngquant", "--force", "--strip", "--speed", "1", "--quality", "0-95", "--output", str(to), str(picture)], check=True)


def emoji(listing, downloads, folder):
    lines = Path(listing).read_text().split("\n")
    commit, paths = lines[0], {}
    for path in lines[1:]:
        if path:
            parts = path.split("/")
            paths[parts[1]] = path

    def fetch(name):
        file = downloads / f"{name}.png"
        if not file.exists():
            with urllib.request.urlopen(f"https://raw.githubusercontent.com/microsoft/fluentui-emoji/{commit}/{urllib.parse.quote(paths[name])}", timeout=30) as answer:
                file.write_bytes(answer.read())
        return file

    wanted = sorted({*APPS, *EMOJI_FOLDERS.values(), *EMOJI_FILES.values(), "File folder"})
    lost = [name for name in wanted if name not in paths]
    assert not lost, lost
    with ThreadPoolExecutor(8) as pool:
        files = dict(zip(wanted, pool.map(fetch, wanted)))
    names = {}
    slug = lambda name: name.lower().replace(" ", "-") + ".png"
    with tempfile.TemporaryDirectory() as work:
        def single(name):
            magick(files[name], "-resize", "128x128", f"PNG32:{work}/{slug(name)}")
            finish(f"{work}/{slug(name)}", folder / slug(name))

        def held(emblem):
            magick(files["File folder"], "-resize", "128x128", "(", files[EMOJI_FOLDERS[emblem]], "-resize", "68x68", ")", "-gravity", "southeast", "-composite", f"PNG32:{work}/f{emblem}.png")
            finish(f"{work}/f{emblem}.png", folder / f"folder-{emblem}.png")

        with ThreadPoolExecutor(8) as pool:
            list(pool.map(single, {*APPS, *EMOJI_FILES.values(), "File folder"}))
            list(pool.map(held, EMOJI_FOLDERS))
    for name, icons in APPS.items():
        for icon in icons.split():
            names.setdefault(kind_of(icon), {})[icon] = slug(name)
    for emblem, icons in FOLDERS.items():
        names["places"].update({icon: f"folder-{emblem}.png" if emblem else slug("File folder") for icon in icons.split()})
    names["mimetypes"] = {icon: slug(EMOJI_FILES[emblem]) for emblem, icons in FILES.items() for icon in icons.split()}
    return {"title": "Emoji", "author": "Microsoft", "license": "MIT", "page": "https://github.com/microsoft/fluentui-emoji", "size": 128, "names": names}


def serenity(checkout, folder):
    source = Path(checkout) / "Base/res/icons/32x32"
    folders = {emblem: SERENITY_FOLDERS.get(emblem, "filetype-folder") for emblem in FOLDERS}
    wanted = {*SERENITY_APPS, *folders.values(), *SERENITY_FILES.values(), *(f"filetype-{one}" for one in SERENITY_CODE.values())}
    lost = [name for name in wanted if not (source / f"{name}.png").exists()]
    assert not lost, lost
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda name: magick(source / f"{name}.png", "-filter", "point", "-resize", "128x128", "-strip", f"PNG8:{folder / (name + '.png')}"), wanted))
    names = {}
    for name, icons in SERENITY_APPS.items():
        for icon in icons.split():
            names.setdefault(kind_of(icon), {})[icon] = f"{name}.png"
    names["places"].update({icon: f"{folders[emblem]}.png" for emblem, icons in FOLDERS.items() for icon in icons.split()})
    names["mimetypes"] = {icon: f"{SERENITY_FILES[emblem]}.png" for emblem, icons in FILES.items() for icon in icons.split()}
    names["mimetypes"].update({icon: f"filetype-{one}.png" for icon, one in SERENITY_CODE.items()})
    return {"title": "SerenityOS", "author": "The SerenityOS developers", "license": "BSD-2-Clause", "page": "https://github.com/SerenityOS/serenity", "size": 128, "names": names}


def main():
    downloads = Path(sys.argv[3])
    downloads.mkdir(exist_ok=True)
    for name, make in (("emoji", lambda folder: emoji(sys.argv[1], downloads, folder)), ("serenity", lambda folder: serenity(sys.argv[2], folder))):
        folder = HERE.parent / "themes" / name
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        info = make(folder)
        (HERE.parent / "themes" / f"{name}.json").write_text(json.dumps(info, separators=(",", ":"), sort_keys=True) + "\n")
        print(name, len(list(folder.iterdir())), sum(map(len, info["names"].values())), sum(file.stat().st_size for file in folder.iterdir()))


if __name__ == "__main__":
    main()
