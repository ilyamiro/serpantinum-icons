import QtQuick
import Quickshell
import Quickshell.Io
import qs.sdk

PluginMain {
    id: root

    readonly property bool allowed: plugin !== null && plugin.permissions.has("exec")
    readonly property bool online: plugin !== null && plugin.permissions.has("network")
    readonly property string state: plugin ? plugin.dataDir + "/before.json" : ""
    readonly property string store: "https://api.pling.com/ocs/v1/content/data?categories=132&format=json&pagesize=20"
    readonly property var order: ["browser", "files", "terminal", "settings", "mail", "music", "games", "chat", "graphics", "code",
        "folder", "documents", "downloads", "songs", "pictures", "text", "image", "audio", "video", "archive"]

    readonly property var chosen: plugin ? plugin.setting("chosen", null) : null
    readonly property string mode: plugin ? plugin.setting("mode", "shell") : "shell"
    readonly property var custom: plugin ? plugin.setting("custom", { "line": "#ffffff", "paper": "#2b2b3b", "accent": "#e0483e" }) : null
    readonly property var modes: ["shell", "accent", "dark", "light", "custom"]
    readonly property string folders: plugin ? plugin.setting("folders", "original") : "original"
    readonly property string folderCustom: plugin ? plugin.setting("folderColor", "#e0483e") : ""
    readonly property string folderColor: {
        if (!plugin || folders === "original") return "";
        return folders === "custom" ? folderCustom : hex(plugin.theme.mauve);
    }
    readonly property var colors: {
        if (!plugin) return null;
        const theme = plugin.theme;
        const shell = { "text": hex(theme.text), "dim": hex(theme.subtext0) };
        ["red", "peach", "yellow", "green", "teal", "blue", "mauve", "pink"].forEach(name => shell[name] = hex(theme[name]));
        const ink = hex(theme.crust), paper = hex(theme.surface1);
        const looks = {
            "shell": { "line": shell.text, "ink": shell.text, "paper": paper, "solid": shell.mauve, "solidInk": ink, "sheet": paper, "accent": shell.mauve },
            "accent": { "line": shell.mauve, "ink": ink, "paper": shell.mauve, "solid": shell.mauve, "solidInk": ink, "sheet": paper, "accent": shell.mauve },
            "dark": { "line": "#1a1a1a", "ink": "#ffffff", "paper": "#1f1f1f", "solid": "#1f1f1f", "solidInk": "#ffffff", "sheet": "#1f1f1f", "accent": shell.mauve },
            "light": { "line": "#ffffff", "ink": "#1a1a1a", "paper": "#ffffff", "solid": "#ffffff", "solidInk": "#1a1a1a", "sheet": "#ffffff", "accent": shell.mauve },
            "custom": { "line": custom.line, "ink": custom.line, "paper": custom.paper, "solid": custom.paper, "solidInk": custom.line, "sheet": custom.paper, "accent": custom.accent }
        };
        return Object.assign(shell, looks[mode] || looks.shell);
    }
    readonly property string paint: colors ? JSON.stringify(colors) : ""

    property bool ready: false
    property bool popupShown: false
    property var themes: []
    property var designs: []
    property var picks: []
    property string current: ""
    property var settled: null

    property string tab: "designs"
    property string query: ""
    property var selected: null
    property int variant: 0
    property var tinted: null

    property var jobs: []
    property var running: null
    property var handle: null
    property int progress: 0
    property bool tinting: false
    property bool tintAgain: false
    property bool painting: false
    property bool paintAgain: false
    property var painted: []
    property string problem: ""
    property string hint: ""

    property var offers: []
    property int page: 0
    property bool more: true
    property bool loading: false
    property bool outdated: false
    property bool unreachable: false
    property bool newest: false

    readonly property var installed: themes.map(theme => fromTheme(theme))
    readonly property var shown: {
        if (tab === "store") return offers;
        const words = query.trim().toLowerCase();
        const list = tab === "installed" ? installed : (tab === "designs" ? designs : picks);
        return words === "" ? list : list.filter(one => (one.title + " " + one.author).toLowerCase().includes(words));
    }
    readonly property bool installing: running !== null && running.slow
    readonly property var theme: {
        if (!selected || selected.kind === "design") return null;
        return selected.kind === "theme" ? themes.find(one => one.id === selected.id) || null : themeOf(selected, variant);
    }
    readonly property var shapes: {
        if (selected && selected.kind === "design") return selected.shapes;
        if (!theme) return ({});
        const fits = theme.tint && folderColor !== "" && tinted !== null && tinted.theme === theme.id;
        return fits ? Object.assign({}, theme.shapes, tinted.shapes) : theme.shapes;
    }

    function hex(value) {
        return String(value).replace(/^#..(?=.{6}$)/, "#");
    }

    function engine(args, done, timeout) {
        let answer = null;
        const job = plugin.run(["python3", "-I", plugin.path + "/icons.py"].concat(args.map(String)), {
            "timeout": timeout || 120000,
            "onLine": line => {
                try {
                    const said = JSON.parse(line);
                    if (said.progress !== undefined) progress = said.progress;
                    else answer = said;
                } catch (error) {
                }
            },
            "onExit": code => {
                if (!answer) answer = { "error": code === -1 ? "python" : (allowed ? "failed" : "blocked"), "detail": "exit code " + code };
                if (answer.error) plugin.log.warn(args[0] + ": " + answer.error + " " + (answer.detail || ""));
                done(answer);
            }
        });
        if (!job) done({ "error": "blocked", "detail": "" });
        return job;
    }

    function differ(one, other) {
        return JSON.stringify(one) !== JSON.stringify(other);
    }

    function add(name, slow, work) {
        jobs = jobs.filter(job => job.name !== name).concat([{ "name": name, "slow": slow, "work": work }]);
        next();
    }

    function next() {
        if (running || jobs.length === 0) return;
        const job = jobs[0];
        jobs = jobs.slice(1);
        running = job;
        progress = 0;
        problem = "";
        job.work(answer => {
            if (running !== job) return;
            if (answer && answer.error) problem = errorText(answer);
            running = null;
            handle = null;
            next();
        });
    }

    function cancel() {
        if (!installing) return;
        if (handle) handle.stop();
        handle = null;
        running = null;
        next();
    }

    function errorText(answer) {
        if (answer.error === "blocked") return plugin.t("blocked", "Allow this plugin to run programs and use the internet in its settings");
        if (answer.error === "python") return plugin.t("missing", "Install {program} to change icons").replace("{program}", "python3");
        if (answer.error === "offline") return plugin.t("offline", "The download did not finish");
        if (answer.error === "changed") return plugin.t("changed", "The file behind this link has changed, so it was not installed");
        if (answer.error === "too_big") return plugin.t("too_big", "This file is too big");
        if (answer.error === "unknown_file") return plugin.t("unknown_file", "This file can't be opened");
        if (answer.error === "not_icons") return plugin.t("not_icons", "There is no icon theme in this file");
        if (answer.error === "exists") return plugin.t("exists", "You already have a theme with this name, so it was left as it is");
        if (answer.error === "in_use") return plugin.t("still_used", "This theme is in use. Choose another one first");
        if (answer.error === "gone") return plugin.t("gone", "This theme is not on the computer any more");
        return plugin.t("failed", "Something went wrong. The plugin's log says more");
    }

    function apply(wanted) {
        if (!allowed) {
            problem = errorText({ "error": "blocked" });
            return;
        }
        plugin.setSetting("chosen", wanted);
        put();
    }

    function put() {
        if (!chosen || !allowed) return;
        add("apply", false, finish => {
            const wanted = chosen;
            const done = answer => {
                if (!answer || !answer.error) settled = wanted;
                else if (!differ(chosen, wanted)) plugin.setSetting("chosen", settled);
                finish(answer);
            };
            if (!wanted) {
                finish(null);
                return;
            }
            if (wanted.design) {
                engine(["paint", wanted.design, paint, state], answer => {
                    if (answer.error) done(answer);
                    else use(answer.theme, "", done);
                });
            } else if (folderColor !== "") {
                engine(["tint", wanted.theme, folderColor], answer => use(answer.error ? wanted.theme : answer.theme, wanted.theme, done));
            } else {
                use(wanted.theme, wanted.theme, done);
            }
        });
    }

    function use(name, base, done) {
        engine(["apply", name, state], answer => {
            if (answer.error) {
                done(answer);
                return;
            }
            current = base;
            const notes = dress(name) ? [] : [answer.shell ? plugin.t("shell_later", "The launcher and dock of the shell change after \"serpantinum restart\" or the next login")
                : plugin.t("shell_never", "The shell's own icons only change if QT_QPA_PLATFORMTHEME is set to qt6ct")];
            if (answer.skipped.length > 0) notes.push(plugin.t("skipped", "Some apps may keep the old icons, because {file} can't be changed").replace("{file}", answer.skipped[0].replace(Quickshell.env("HOME"), "~")));
            hint = notes.join("\n");
            engine(["tidy", name], () => done(null));
        });
    }

    function dress(name) {
        if (!plugin.themeControl || !plugin.themeControl.setIcons) return false;
        plugin.themeControl.setIcons(name);
        return true;
    }

    function choose(one, at) {
        if (one.kind === "design") apply({ "design": one.id });
        else if (one.kind === "theme") apply({ "theme": one.id });
        else {
            const installed = themeOf(one, at);
            if (installed) apply({ "theme": installed.id });
            else download(one, at);
        }
    }

    function download(one, at) {
        if (!online) {
            problem = errorText({ "error": "blocked" });
            return;
        }
        const offer = one.variants[at];
        const request = Object.assign({}, offer, {
            "info": { "from": one.id, "variant": offer.title, "author": one.author, "license": one.license, "page": one.page }
        });
        add("bring", true, done => {
            const job = running;
            renew(request, () => {
                if (running === job) fetched(["get", JSON.stringify(request)], false, done);
            });
        });
    }

    function renew(request, done) {
        if (!request.pling) {
            done();
            return;
        }
        plugin.fetch("https://api.pling.com/ocs/v1/content/data/" + request.pling + "?format=json", {}, (status, text, json) => {
            const files = json && Array.isArray(json.data) && json.data.length > 0 ? offer(json.data[0]).variants : [];
            const bare = name => name.replace(/[\d.-]+/g, "");
            const fresh = files.find(one => one.name === request.name) || files.find(one => bare(one.name) === bare(request.name));
            if (fresh) Object.assign(request, { "url": fresh.url, "md5": fresh.md5, "name": fresh.name });
            done();
        });
    }

    function importFile(path) {
        add("bring", true, done => fetched(["import", path], true, done));
    }

    function fetched(args, show, done) {
        if (args[0] === "get" && !online) {
            done({ "error": "blocked" });
            return;
        }
        const job = running;
        handle = engine(args, answer => {
            if (running !== job) return;
            handle = null;
            if (answer.error) {
                done(answer);
                return;
            }
            refresh(() => {
                if (running !== job) return;
                const theme = fitting(themes.filter(one => answer.themes.includes(one.id)));
                if (!theme) {
                    done({ "error": "not_icons" });
                    return;
                }
                if (show) {
                    tab = "installed";
                    query = "";
                    selected = installed.find(one => one.id === theme.id) || null;
                }
                done(null);
                apply({ "theme": theme.id });
            });
        }, 3600000);
    }

    function remove(one, at) {
        const names = one.kind === "theme" ? [one.id] : family(one, at).map(theme => theme.id);
        add("remove " + names[0], false, done => engine(["remove"].concat(names), answer => {
            refresh(() => {
                if (selected && selected.kind === "theme" && !themes.some(theme => theme.id === selected.id)) selectCurrent();
                done(answer);
            });
        }));
    }

    function reset() {
        plugin.setSetting("chosen", null);
        add("apply", false, done => engine(["reset", state], answer => {
            if (answer.error) {
                if (!chosen) plugin.setSetting("chosen", settled);
                done(answer);
                return;
            }
            settled = null;
            hint = "";
            if (answer.shell !== undefined) dress(answer.shell);
            if (answer.theme) current = answer.theme;
            refresh(() => {
                selectCurrent();
                done(null);
            });
        }));
    }

    function setMode(value) {
        plugin.setSetting("mode", value);
    }

    function setCustom(part, value) {
        if (part === "folders") {
            plugin.setSetting("folderColor", value);
            setFolders("custom");
            return;
        }
        const next = Object.assign({}, custom);
        next[part] = value;
        plugin.setSetting("custom", next);
        setMode("custom");
    }

    function setFolders(value) {
        plugin.setSetting("folders", value);
    }

    function refresh(done) {
        engine(["list"], answer => {
            if (!answer.themes) problem = errorText(answer);
            else if (differ(answer.themes, themes)) themes = answer.themes;
            if (done) done();
        });
    }

    function refreshDesigns(done) {
        if (done) painted = painted.concat([done]);
        if (painting) {
            paintAgain = true;
            return;
        }
        painting = true;
        paintAgain = false;
        engine(["designs", plugin.cacheDir + "/designs", paint], answer => {
            painting = false;
            if (paintAgain) {
                refreshDesigns();
                return;
            }
            const fresh = (answer.designs || []).map(one => Object.assign({ "kind": "design", "keys": Object.keys(one.shapes), "variants": [] }, one));
            if (answer.designs && differ(fresh, designs)) {
                designs = fresh;
                if (selected && selected.kind === "design") selected = designs.find(one => one.id === selected.id) || null;
            }
            const waiting = painted;
            painted = [];
            waiting.forEach(call => call());
        });
    }

    function open() {
        if (!selected && designs.length > 0) selectCurrent();
        let waiting = 2;
        const done = () => {
            waiting--;
            if (waiting === 0 && !selected) selectCurrent();
        };
        refresh(done);
        refreshDesigns(done);
        tint();
        if (tab === "store" && offers.length === 0) find(true);
    }

    function selectCurrent() {
        const design = chosen && chosen.design ? designs.find(one => one.id === chosen.design) : null;
        const theme = chosen && chosen.theme ? installed.find(one => one.id === chosen.theme) : null;
        selected = design || theme || designs[0] || null;
        if (selected) tab = selected.kind === "design" ? "designs" : "installed";
    }

    function tint() {
        if (!popupShown || !allowed || !theme || !theme.tint || folderColor === "") return;
        if (tinting) {
            tintAgain = true;
            return;
        }
        tinting = true;
        tintAgain = false;
        const id = theme.id;
        engine(["tinted", id, folderColor, plugin.cacheDir + "/folders"], answer => {
            tinting = false;
            if (tintAgain) tint();
            else if (answer.shapes) tinted = { "theme": id, "shapes": answer.shapes };
        });
    }

    function plain(text) {
        return text.replace(/<|&(?=lt;)/g, "$&\u2060");
    }

    function fromTheme(theme) {
        return {
            "kind": "theme",
            "id": theme.id,
            "title": plain(theme.title),
            "author": theme.info.author || "",
            "license": theme.info.license || "",
            "page": theme.info.page || "",
            "shapes": theme.shapes,
            "keys": Object.keys(theme.shapes),
            "mine": theme.mine,
            "variants": []
        };
    }

    function family(one, at) {
        const offer = one.variants[at];
        return offer ? themes.filter(theme => theme.mine && theme.info.from === one.id && theme.info.variant === offer.title) : [];
    }

    function fitting(list) {
        const dark = plugin.theme.base.hslLightness < 0.5 ? list.find(theme => /[-_ ]dark$/i.test(theme.id)) : null;
        return dark || list.find(theme => theme.info.main) || list[0] || null;
    }

    function themeOf(one, at) {
        const list = family(one, at);
        return list.find(theme => isCurrent(theme.id)) || fitting(list);
    }

    function isCurrent(id) {
        return chosen ? chosen.theme === id : current === id;
    }

    function inUse(one, at) {
        if (!one) return false;
        if (one.kind === "design") return chosen !== null && chosen.design === one.id;
        if (one.kind === "theme") return isCurrent(one.id);
        return family(one, at).some(theme => isCurrent(theme.id));
    }

    function find(again) {
        if (!online) {
            unreachable = true;
            return;
        }
        if (loading) {
            outdated = outdated || again;
            return;
        }
        if (again) {
            page = 0;
            more = true;
        }
        if (!more) return;
        loading = true;
        outdated = false;
        const words = query.trim();
        plugin.fetch(store + "&sortmode=" + (newest ? "new" : "high") + "&page=" + page + (words === "" ? "" : "&search=" + encodeURIComponent(words)), {}, (status, text, json) => {
            loading = false;
            if (outdated) {
                find(true);
                return;
            }
            unreachable = json === null || !Array.isArray(json.data);
            if (unreachable) return;
            const known = page === 0 ? [] : offers;
            const fresh = json.data.map(offer).filter(one => one.variants.length > 0 && !known.some(other => other.id === one.id));
            more = json.data.length > 0 && (page + 1) * 20 < json.totalitems;
            page++;
            offers = known.concat(fresh);
            if (more && offers.length < 8) find(false);
        });
    }

    function offer(data) {
        const variants = [];
        for (let at = 1; data["downloadlink" + at] !== undefined; at++) {
            const name = String(data["downloadname" + at] || "");
            const url = String(data["downloadlink" + at]);
            if (/^https:/.test(url) && /\.(zip|tar|tgz|tar\.\w+|7z|rar)$/i.test(name)) variants.push({
                "title": plain(name.replace(/\.(tar\.\w+|\w+)$/i, "")),
                "name": name,
                "url": url,
                "md5": String(data["downloadmd5sum" + at] || ""),
                "size": Number(data["downloadsize" + at]) || 0,
                "pling": data.id
            });
        }
        return {
            "kind": "store",
            "id": "pling-" + data.id,
            "title": plain(String(data.name)),
            "author": String(data.personid || ""),
            "license": "",
            "page": /^https:/.test(data.detailpage) ? data.detailpage : "",
            "image": /^https:/.test(data.smallpreviewpic1) ? data.smallpreviewpic1 : "",
            "downloads": Number(data.downloads) || 0,
            "variants": variants
        };
    }

    function byName(name) {
        const words = name.trim().toLowerCase();
        const same = one => one.id.toLowerCase() === words || one.title.toLowerCase() === words;
        return designs.find(same) || installed.find(same) || picks.find(same) || null;
    }

    function start() {
        engine(["current", state], answer => {
            if (answer.error || current !== "") return;
            if (chosen && !answer.ours) plugin.setSetting("chosen", null);
            current = answer.base;
            settled = chosen;
            if (!chosen) return;
            dress(answer.theme);
            if (chosen.design || folderColor !== "") put();
        });
        refresh();
        refreshDesigns();
    }

    onLoaded: {
        ready = true;
        picks = JSON.parse(picksFile.text()).map(one => Object.assign({ "kind": "pick" }, one));
        if (allowed) start();
    }
    onAllowedChanged: if (ready && allowed) start()
    onPaintChanged: if (ready) Qt.callLater(repaint)
    onFolderColorChanged: if (ready) Qt.callLater(refold)
    onSelectedChanged: variant = selected ? Math.max(0, selected.variants.findIndex((one, at) => inUse(selected, at))) : 0
    onThemeChanged: Qt.callLater(tint)
    onPopupShownChanged: {
        if (popupShown) {
            open();
            return;
        }
        problem = "";
        hint = "";
    }
    onTabChanged: if (tab === "store" && offers.length === 0) find(true)
    onQueryChanged: if (tab === "store") Qt.callLater(find, true)
    onNewestChanged: find(true)

    function repaint() {
        if (chosen && chosen.design) put();
        if (popupShown) refreshDesigns();
    }

    function refold() {
        if (chosen && chosen.theme) put();
        tint();
    }

    FileView {
        id: picksFile

        path: root.plugin ? root.plugin.path + "/picks.json" : ""
        blockLoading: true
    }

    Ipc {
        function use(name: string): string {
            root.refresh(() => root.refreshDesigns(() => {
                const one = root.byName(name);
                if (one) root.choose(one, 0);
                else root.plugin.log.warn("no icons named " + name);
            }));
            return "";
        }

        function reset() {
            root.reset();
        }

        function status(): string {
            return root.chosen && root.chosen.design ? root.chosen.design : root.current;
        }
    }
}
