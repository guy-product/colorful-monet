"""Build terminal theme files from ../palette.json, plus the copies the setup
guides use: ../mac/ghostty and ../windows/wmux-config.toml.

Run: py -I build.py   (or python3 -I build.py; stdlib only)
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
PAL = json.loads((HERE.parent / "palette.json").read_text(encoding="utf-8"))

NAME = PAL["name"]
BG = PAL["background"]
FG = PAL["foreground"]
CURSOR = PAL["cursor"]
SEL_BG = PAL["selection-background"]
SEL_FG = PAL["selection-foreground"]
ANSI = [PAL["palette"][str(i)] for i in range(16)]
NAMES = ["black", "red", "green", "yellow", "blue", "purple", "cyan", "white"]
NAMES_PLAIN = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
VSCODE = ["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"]


def write(rel, text):
    path = HERE / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", rel)


def ghostty_body():
    lines = [
        f"background = {BG}",
        f"foreground = {FG}",
        f"cursor-color = {CURSOR}",
        f"selection-background = {SEL_BG}",
        f"selection-foreground = {SEL_FG}",
    ]
    lines += [f"palette = {i}={c}" for i, c in enumerate(ANSI)]
    return "\n".join(lines) + "\n"


def mac_ghostty(slug):
    """The Mac installer's copy: the same colors under the file's own header lines."""
    path = HERE.parent / "mac" / "ghostty" / slug
    old = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    head = [line for line in old if line.startswith("#")]
    head = head or [f"# {NAME}: Ghostty theme for Claude Code sessions.", "# Generated from palette.json."]
    return "\n".join(head) + "\n" + ghostty_body()


def wmux_scheme():
    slots = ", ".join(f'"{c}"' for c in ANSI)
    return (
        f'\n[terminal.colors.schemes."{NAME}"]\n'
        f'background = "{BG}"\nforeground = "{FG}"\ncursor = "{CURSOR}"\n'
        f'selection-background = "{SEL_BG}"\nselection-foreground = "{SEL_FG}"\n'
        f"palette = [{slots}]\n"
    )


def windows_terminal():
    scheme = {
        "name": NAME,
        "background": BG,
        "foreground": FG,
        "cursorColor": CURSOR,
        "selectionBackground": SEL_BG,
    }
    for i, n in enumerate(NAMES):
        scheme[n] = ANSI[i]
    for i, n in enumerate(NAMES):
        scheme["bright" + n.capitalize()] = ANSI[i + 8]
    return json.dumps(scheme, indent=4) + "\n"


def rgb_floats(hexcolor):
    h = hexcolor.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def iterm_color(key, hexcolor):
    r, g, b = rgb_floats(hexcolor)
    return (
        f"\t<key>{escape(key)}</key>\n\t<dict>\n"
        "\t\t<key>Alpha Component</key>\n\t\t<real>1</real>\n"
        f"\t\t<key>Blue Component</key>\n\t\t<real>{b:.6f}</real>\n"
        "\t\t<key>Color Space</key>\n\t\t<string>sRGB</string>\n"
        f"\t\t<key>Green Component</key>\n\t\t<real>{g:.6f}</real>\n"
        f"\t\t<key>Red Component</key>\n\t\t<real>{r:.6f}</real>\n"
        "\t</dict>\n"
    )


def iterm2():
    entries = [(f"Ansi {i} Color", c) for i, c in enumerate(ANSI)]
    entries += [
        ("Background Color", BG),
        ("Bold Color", FG),
        ("Cursor Color", CURSOR),
        ("Cursor Text Color", BG),
        ("Foreground Color", FG),
        ("Selected Text Color", SEL_FG),
        ("Selection Color", SEL_BG),
    ]
    body = "".join(iterm_color(k, c) for k, c in entries)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
        '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
        '<plist version="1.0">\n<dict>\n' + body + "</dict>\n</plist>\n"
    )


def vscode():
    colors = {
        "terminal.background": BG,
        "terminal.foreground": FG,
        "terminalCursor.foreground": CURSOR,
        "terminal.selectionBackground": SEL_BG,
    }
    for i, n in enumerate(VSCODE):
        colors[f"terminal.ansi{n}"] = ANSI[i]
    for i, n in enumerate(VSCODE):
        colors[f"terminal.ansiBright{n}"] = ANSI[i + 8]
    return json.dumps({"workbench.colorCustomizations": colors}, indent=4) + "\n"


def kitty():
    lines = [
        f"# {NAME}",
        f"background {BG}",
        f"foreground {FG}",
        f"cursor {CURSOR}",
        f"cursor_text_color {BG}",
        f"selection_background {SEL_BG}",
        f"selection_foreground {SEL_FG}",
    ]
    lines += [f"color{i} {c}" for i, c in enumerate(ANSI)]
    return "\n".join(lines) + "\n"


def alacritty():
    def block(offset):
        return "\n".join(f'{n} = "{ANSI[i + offset]}"' for i, n in enumerate(NAMES_PLAIN))

    return (
        f"# {NAME}\n"
        "[colors.primary]\n"
        f'background = "{BG}"\nforeground = "{FG}"\n\n'
        "[colors.cursor]\n"
        f'cursor = "{CURSOR}"\ntext = "{BG}"\n\n'
        "[colors.selection]\n"
        f'background = "{SEL_BG}"\ntext = "{SEL_FG}"\n\n'
        "[colors.normal]\n" + block(0) + "\n\n"
        "[colors.bright]\n" + block(8) + "\n"
    )


def variants():
    """The base palette (black background), then each variant laid over it."""
    yield PAL
    for over in PAL.get("variants", {}).values():
        v = {k: val for k, val in PAL.items() if k != "variants"}
        v.update({k: val for k, val in over.items() if k != "palette"})
        v["palette"] = {**PAL["palette"], **over.get("palette", {})}
        yield v


def use(v):
    global NAME, BG, FG, CURSOR, SEL_BG, SEL_FG, ANSI
    NAME, BG, FG, CURSOR = v["name"], v["background"], v["foreground"], v["cursor"]
    SEL_BG, SEL_FG = v["selection-background"], v["selection-foreground"]
    ANSI = [v["palette"][str(i)] for i in range(16)]


def main():
    wmux_config = ""
    for v in variants():
        use(v)
        slug = v["slug"]
        write(f"ghostty/{slug}", ghostty_body())
        write(f"wmux/{NAME}.theme", f"# {NAME}\n" + ghostty_body())
        write(f"windows-terminal/{slug}.json", windows_terminal())
        write(f"iterm2/{NAME}.itermcolors", iterm2())
        write(f"vscode/{slug}-settings-snippet.json", vscode())
        write(f"kitty/{slug}.conf", kitty())
        write(f"alacritty/{slug}.toml", alacritty())
        write(f"../mac/ghostty/{slug}", mac_ghostty(slug))
        wmux_config += wmux_scheme()
        if slug == PAL["default"]:
            default = NAME
    write("../windows/wmux-config.toml", f'[terminal.colors]\ndefault = "{default}"\n' + wmux_config)


if __name__ == "__main__":
    main()
