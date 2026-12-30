# Icons

Pick, recolor and import icon themes from the bar of [Serpantinum](https://github.com/ilyamiro/serpantinum).

- 14 designs that come with it. Eight follow the colors of your shell and change along with it, six of those take your own colors too. Two are Microsoft's 3D emoji and the pixel art of SerenityOS
- 50 recommended themes, and the whole icon store of [pling.com](https://www.pling.com/browse?cat=132)
- Folders in the accent color of your shell or any other, for most themes and not only for those that offer it
- Your own files: `.zip`, `.tar.*`, `.7z`, `.rar`, or the `index.theme` in a folder
- 20 icons of each theme are shown before you choose
- A button that brings your old icons back

![Icons](preview.png)

## Install

```sh
serpantinum plugin install serpantinum.icons
```

Add **Icons** to the bar and click it, or open it from the launcher or the menu of the shell. It needs `python3`. `.7z` and `.rar` files also need `7z` or `bsdtar`.

## When icons change

The shell and GTK apps change right away, other apps at the latest when you open them again.

Serpantinum 2.8.3 can't change its own icons while it runs. There, the launcher and dock follow after `serpantinum restart` or the next login, and only if `QT_QPA_PLATFORMTHEME` is set to `qt6ct`, as the shell's own Hyprland and niri configs do.

The designs cover about 850 apps. Emoji and SerenityOS cover the common ones. Everything a design lacks comes from the theme you had before.

## What it changes

- Themes go to `~/.local/share/icons`. It only deletes the ones it put there
- The icon theme in gsettings, in the GTK 3 and 4 `settings.ini`, in `qt5ct.conf` and `qt6ct.conf`, and in `kdeglobals`. Files that do not exist are left alone, except for the one of `qt6ct` or `qt5ct` if that is what your Qt apps use, and `settings.ini` if gsettings does not work

**Restore old icons** puts all of that back. Press it before you remove the plugin, because the icons stay otherwise.

## Commands

```sh
serpantinum plugin popup serpantinum.icons icons toggle
serpantinum plugin ipc serpantinum.icons use Cookie
serpantinum plugin ipc serpantinum.icons reset
serpantinum plugin ipc serpantinum.icons status
```

`use` takes the name of a design, of an installed theme or of a recommended one.

## Privacy

Nothing is loaded until you ask for it. The store tab talks to pling.com, which sees what you search for. Recommended themes come from pling.com or GitHub. Those from GitHub are checked against a known checksum, those from pling.com against the one it gives. A download is only read for pictures, and nothing in it is ever run.

It asks for the permission to run programs, for `python3`, for internet access, for the store and the downloads, and for theme control, to change the icons of the shell.

## Credits

The shapes, colors, folders and files of the designs are part of this plugin, under the MIT license. The drawings on them were converted for it, and their sizes and colors were changed to fit:

| | By | License |
| --- | --- | --- |
| [Arcticons](https://github.com/Arcticons-Team/Arcticons) | Donnnno and contributors | [CC-BY-SA-4.0](licenses/CC-BY-SA-4.0.txt), scripts GPL-3.0 |
| [Lawnicons](https://github.com/LawnchairLauncher/lawnicons) | The Lawnchair Launcher contributors | [Apache-2.0](licenses/Apache-2.0.txt) |
| [Material Symbols](https://github.com/google/material-design-icons) | Google | [Apache-2.0](licenses/Apache-2.0.txt) |
| [Simple Icons](https://github.com/simple-icons/simple-icons) | The Simple Icons contributors | CC0-1.0 |
| [Phosphor](https://github.com/phosphor-icons/core) | Phosphor Icons | [MIT](licenses/Phosphor.txt) |
| [Material Icon Theme](https://github.com/material-extensions/vscode-material-icon-theme) | Material Extensions | [MIT](licenses/Material-Icon-Theme.txt) |
| [Catppuccin Icons](https://github.com/catppuccin/vscode-icons) | Catppuccin | [MIT](licenses/Catppuccin.txt) |
| [Fluent Emoji](https://github.com/microsoft/fluentui-emoji) | Microsoft | [MIT](licenses/Fluent-Emoji.txt) |
| [SerenityOS](https://github.com/SerenityOS/serenity) | The SerenityOS developers | [BSD-2-Clause](licenses/SerenityOS.txt) |

The logos belong to their owners, and are only there so that you recognize the apps.

The recommended themes are not part of the plugin, only small pictures of them are. They are downloaded from their authors:

| | By | License |
| --- | --- | --- |
| [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) | Papirus Development Team | GPL-3.0 |
| [Tela](https://www.pling.com/p/1279924) | Vince Liuice | GPL-3.0 |
| [WhiteSur](https://www.pling.com/p/1405756) | Vince Liuice | GPL-3.0 |
| [Tela circle](https://www.pling.com/p/1359276) | Vince Liuice | GPL-3.0 |
| [Colloid](https://www.pling.com/p/1661983) | Vince Liuice | GPL-3.0 |
| [Candy](https://www.pling.com/p/1305251) | Eliver Lara | GPL-3.0 |
| [Fluent](https://www.pling.com/p/1477945) | Vince Liuice | GPL-3.0 |
| [Reversal](https://www.pling.com/p/1340791) | Yeyushengfan258 | GPL-3.0 |
| [Kora](https://www.pling.com/p/1256209) | bikass | GPL-3.0 |
| [BeautyLine](https://www.pling.com/p/1425426) | Sajjad606 | GPL-3.0 |
| [Gruvbox Plus](https://github.com/SylEleuth/gruvbox-plus-icon-pack) | SylEleuth | GPL-3.0 |
| [Nordzy](https://github.com/MolassesLover/Nordzy-icon) | Molasses | GPL-3.0 |
| [Qogir](https://www.pling.com/p/1296407) | Vince Liuice | GPL-3.0 |
| [Hatter](https://www.pling.com/p/2146096) | Mibea | GPL-3.0 |
| [McMojave circle](https://www.pling.com/p/1305429) | Vince Liuice | GPL-3.0 |
| [Vimix](https://www.pling.com/p/1273372) | Vince Liuice | CC-BY-SA-4.0 |
| [Newaita](https://www.pling.com/p/1625931) | Cybernix | GPL-3.0 |
| [La Capitaine](https://github.com/keeferrourke/la-capitaine-icon-theme) | Keefer Rourke | GPL-3.0 |
| [Flatery](https://www.pling.com/p/1332404) | Cybernix | CC-BY-NC-SA-3.0 |
| [MoreWaita](https://github.com/somepaulo/MoreWaita) | Paulo | GPL-3.0 |
| [Monochrome](https://www.pling.com/p/2303161) | dirn | GPL-3.0 |
| [Buuf](https://www.pling.com/p/1012233) | Mattahan, nestort | CC-BY-NC-SA-3.0 |
| [Chicago95](https://github.com/grassmunk/Chicago95) | Grassmunk | GPL-3.0 |
| [BeautyDream](https://www.pling.com/p/2128085) | Sajjad606 | GPL-3.0 |
| [Win11](https://www.pling.com/p/1546069) | Yeyushengfan258 | GPL-3.0 |
| [Infinity Glass](https://www.pling.com/p/2112373) | naruto-uzumaki | GPL-3.0 |
| [BeautySolar](https://www.pling.com/p/2037657) | Sajjad606 | GPL-3.0 |
| [Haiku](https://www.pling.com/p/2087825) | Haiku, Inc. | MIT |
| [Lyra](https://www.pling.com/p/1460991) | Yeyushengfan258 | GPL-3.0 |
| [Zafiro](https://www.pling.com/p/1209330) | zayronXIO | AGPL-3.0 |
| [Sours](https://www.pling.com/p/2214536) | tully-t | GPL-3.0 |
| [We10X](https://www.pling.com/p/1366371) | Yeyushengfan258 | GPL-3.0 |
| [Cupertino](https://www.pling.com/p/1102582) | umayanga | LGPL-3.0 |
| [Technotronic](https://www.pling.com/p/1999292) | dreifacherspass | CC-BY-SA-4.0 |
| [Pure](https://www.pling.com/p/2297060) | mjkim0727 | GPL-3.0 |
| [Uos](https://www.pling.com/p/1349376) | zayronXIO | CC-BY-SA-4.0 |
| [Inverse](https://www.pling.com/p/1344791) | Yeyushengfan258 | GPL-3.0 |
| [Bloom](https://www.pling.com/p/1481977) | hendra | GPL-3.0 |
| [Win10Sur](https://www.pling.com/p/1440037) | Yeyushengfan258 | GPL-3.0 |
| [Oranchelo](https://www.pling.com/p/1015801) | zayronXIO | GPL-3.0 |
| [Miya](https://www.pling.com/p/1715694) | Yeyushengfan258 | GPL-3.0 |
| [Catalina](https://www.pling.com/p/1309810) | zayronXIO | AGPL-3.0 |
| [Obsidian](https://github.com/madmaxms/iconpack-obsidian) | madmaxms | GPL-3.0 |
| [Antu](https://www.pling.com/p/1188266) | Fabian Alexis | CC-BY-SA-3.0 |
| [Rowaita](https://www.pling.com/p/1877058) | grasey | GPL-3.0 |
| [Manasarovar](https://www.pling.com/p/1469971) | tarma | GPL-3.0 |
| [FairyWren](https://www.pling.com/p/2330107) | freshdoctor | GPL-3.0 |
| [Suru++](https://github.com/suru-plus/suru-plus) | Gusbemacbe | GPL-3.0 |
| [McMuse circle](https://www.pling.com/p/1362227) | Yeyushengfan258 | GPL-3.0 |
| [Oxylite](https://www.pling.com/p/2055724) | mx-2 | GPL-3.0 |

`art/` holds the scripts that build the designs and the list.
