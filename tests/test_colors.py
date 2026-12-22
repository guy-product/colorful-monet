"""Checks for the builders, the setup scripts and the numbers in the guides.

Run from the repo root: py -B tests/test_colors.py   (or python3 -B; stdlib only)
Works on a copy in a temp folder with its own home folder.
"""
import json, os, re, shutil, struct, subprocess, sys, tempfile, tomllib, unittest, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAL = json.loads((ROOT / "palette.json").read_text(encoding="utf-8"))
COUNT = 1 + len(PAL["variants"])


def read(rel, root=ROOT):
    return (root / rel).read_text(encoding="utf-8")


def run(*cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, **kw)


def png_column(path, x):
    """The color of every pixel in column x of an 8-bit RGB picture, top to bottom."""
    data, pos, idat = path.read_bytes(), 8, b""
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        if kind == b"IHDR":
            width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert (depth, color, interlace) == (8, 2, 0), path
        elif kind == b"IDAT":
            idat += body
        pos += size + 12
    raw, end, above, out = zlib.decompress(idat), (x + 1) * 3, bytes((x + 1) * 3), []
    for y in range(height):
        start = y * (width * 3 + 1)
        how, line = raw[start], bytearray(raw[start + 1:start + 1 + end])
        for i in range(end):
            a, b, c = (line[i - 3], above[i], above[i - 3]) if i > 2 else (0, above[i], 0)
            p = a + b - c
            line[i] = (line[i] + (0, a, b, (a + b) // 2, min((a, b, c), key=lambda v: abs(p - v)))[how]) & 255
        above = line
        out.append("#" + line[-3:].hex())
    return out


class Copy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.repo = self.tmp / "repo"
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns(".git", "__pycache__"))

    def py(self, script):
        out = run(sys.executable, "-B", str(self.repo / script))
        self.assertEqual(out.returncode, 0, out.stderr)


class Build(Copy):
    def test_the_repo_matches_its_palette(self):
        self.py("terminals/build.py")
        for folder in ("terminals", "mac/ghostty", "windows"):
            for f in (self.repo / folder).rglob("*"):
                if f.is_file():
                    rel = f.relative_to(self.repo)
                    self.assertEqual(f.read_bytes(), (ROOT / rel).read_bytes(), rel)

    def test_an_edited_color_reaches_the_mac_and_wmux_copies(self):
        pal = json.loads(read("palette.json"))
        pal["variants"]["rouen-cathedral"]["palette"]["1"] = "#123456"
        (self.repo / "palette.json").write_text(json.dumps(pal), encoding="utf-8")
        self.py("terminals/build.py")
        self.assertIn("palette = 1=#123456", read("mac/ghostty/rouen-cathedral", self.repo))
        colors = tomllib.loads(read("windows/wmux-config.toml", self.repo))["terminal"]["colors"]
        self.assertEqual(colors["schemes"]["Rouen Cathedral"]["palette"][1], "#123456")
        self.assertEqual(colors["schemes"]["Neon"]["palette"][1], "#ff3b5c")
        self.assertEqual(colors["default"], "Rouen Cathedral")


class Pages(Copy):
    def cards(self, page):
        return {re.sub(r"\s*<.*", "", c.split("<h2>")[1]): c for c in page.split("<section")[1:]}

    def frames(self, style, mode):
        """The mod's frame colors, read from its source."""
        block = read("mod/colorful-monet/hooks/register.tsx").split(f"  {style}: {{")[1].split(f"{mode}: {{")[1].split("}")[0]
        c = dict(re.findall(r"(\w+): '(#\w+)'", block))
        return {c[k] for k in ("mag", "red", "diff", "yaml")}

    def check_frames(self, cards):
        for name, style, mode in (("Rouen Cathedral", "soft", "dark"), ("Poppies", "soft", "dark"),
                                  ("Giverny", "soft", "light"), ("Neon", "neon", "dark"), ("Neon Light", "neon", "light")):
            self.assertEqual(set(re.findall(r"border-color:(#\w+)", cards[name])), self.frames(style, mode), name)

    def test_monet_page(self):
        page = read("monet/monet.html")
        cards = self.cards(page)
        self.assertEqual(len(cards), COUNT)
        soft = sum("Neon" not in n for n in cards)
        self.assertIn(f"{soft} soft palettes", page)
        self.check_frames(cards)
        self.py("monet/build_monet.py")
        self.assertEqual(read("monet/monet.html", self.repo), page)

    def test_gallery_page(self):
        self.check_frames(self.cards(read("preview/gallery.html")))

    def test_readme_pictures_show_the_page_colors(self):
        cards = self.cards(read("monet/monet.html"))
        pictures = re.findall(r"!\[([^\]]+)\]\((docs/images/[^)]+)\)", read("README.md"))
        self.assertTrue(pictures)
        for name, rel in pictures:
            column = png_column(ROOT / rel, 850)  # right of the text, so only the frames count
            self.assertEqual(column[0], re.search(r"background:(#\w+)", cards[name])[1], name)
            self.assertEqual(set(re.findall(r"border-color:(#\w+)", cards[name])) - set(column), set(), name)


class Guides(unittest.TestCase):
    def test_palette_counts(self):
        self.assertIn(f"all {COUNT} palettes", read("windows/README.md"))
        self.assertIn(f"All {COUNT} side by side", read("README.md"))

    def test_mod_paths_exist_from_the_repo_root(self):
        paths = re.findall(r"--plugin-dir (\S+?)`", read("mac/README.md"))
        self.assertTrue(paths)
        for p in paths:
            self.assertTrue((ROOT / p).is_dir(), p)

    def test_mod_readme_says_auto_gets_the_dark_terminal_colors(self):
        self.assertIn("Auto (match terminal) theme always gets the dark-terminal colors", read("mod/colorful-monet/README.md"))


class MacInstaller(Copy):
    def install(self, home, *args):
        bin_ = self.tmp / "bin"
        bin_.mkdir(exist_ok=True)
        shim = bin_ / "python3"
        shim.write_text(f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" "$@"\n', newline="\n")
        shim.chmod(0o755)
        env = {**os.environ, "HOME": home.as_posix(), "PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}"}
        out = run(shutil.which("sh"), (self.repo / "mac/install.sh").as_posix(), *args, env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_json_settings_are_written_through_symlinks(self):
        home = self.tmp / "home"
        dots = home / "dotfiles"
        dots.mkdir(parents=True)
        for folder, name in ((".claude", "settings.json"), (".config/cmux", "cmux.json")):
            (home / folder).mkdir(parents=True)
            (dots / name).write_text('{"a": 1}')
            try:
                (home / folder / name).symlink_to(dots / name)
            except OSError:
                self.skipTest("cannot make symlinks here")
        self.install(home)
        self.assertTrue((home / ".claude/settings.json").is_symlink())
        self.assertTrue((home / ".config/cmux/cmux.json").is_symlink())
        self.assertEqual(json.loads((dots / "settings.json").read_text()), {"a": 1, "theme": "dark-ansi"})
        self.assertEqual(json.loads((dots / "cmux.json").read_text()), {"a": 1, "app": {"globalFontMagnification": 130}})

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_plain_settings_still_work(self):
        home = self.tmp / "home"
        (home / ".claude").mkdir(parents=True)
        (home / ".claude/settings.json").write_text('{"a": 1}')
        self.install(home)
        self.assertEqual(json.loads((home / ".claude/settings.json").read_text()), {"a": 1, "theme": "dark-ansi"})
        self.assertEqual(len(list((home / ".claude").glob("settings.json.*.bak"))), 1)

    COLORS = ["palette = 1=#ff0000", "background = #101010", "  foreground=#eeeeee", "cursor-color = #ffffff",
              "selection-background = #333333", "selection-foreground = #dddddd"]
    KEPT = ["# my config", "font-size = 14", "background-opacity = 0.9", "cursor-style = bar",
            "selection-clear-on-typing = false", "# background = #222222"]

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_ghostty_colors_that_override_the_theme_are_commented_out(self):
        config = self.tmp / "home/.config/ghostty/config"
        config.parent.mkdir(parents=True)
        before = "\n".join(["theme = old"] + self.COLORS + self.KEPT) + "\n"
        config.write_text(before, newline="\n")
        self.install(self.tmp / "home", "giverny")
        after = config.read_text().splitlines()
        self.assertEqual([l for l in after if not l.startswith("# colorful-monet: ")], ["theme = giverny"] + self.KEPT)
        marked = [l for l in after if l.startswith("# colorful-monet: ")]
        self.assertEqual([l.split("win: ", 1)[-1] for l in marked], self.COLORS)
        # the README's undo step: copy the backup back
        backup, = config.parent.glob("config.*.bak")
        shutil.copyfile(backup, config)
        self.assertEqual(config.read_bytes(), before.encode())

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_a_second_run_changes_nothing_in_the_ghostty_config(self):
        config = self.tmp / "home/.config/ghostty/config"
        config.parent.mkdir(parents=True)
        config.write_text("\n".join(self.COLORS + self.KEPT) + "\n", newline="\n")
        self.install(self.tmp / "home", "giverny")
        once = config.read_bytes()
        self.install(self.tmp / "home", "giverny")
        self.assertEqual(config.read_bytes(), once)
        self.assertEqual(len(list(config.parent.glob("config.*.bak"))), 1)

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_a_macos_ghostty_config_with_colors_gets_a_warning(self):
        folder = self.tmp / "home/Library/Application Support/com.mitchellh.ghostty"
        folder.mkdir(parents=True)
        for name in ("config", "config.ghostty"):
            for line, warns in (("theme = old", True), ("background = #101010", True),
                                ("font-size = 14\nbackground-opacity = 0.9\n# theme = old", False)):
                with self.subTest(name=name, line=line):
                    (folder / name).write_text(line + "\n", newline="\n")
                    out = self.install(self.tmp / "home", "giverny")
                    self.assertEqual(f"{name} has theme or color lines" in out, warns, out)
                    self.assertEqual((folder / name).read_text(), line + "\n")
                    self.assertEqual([p.name for p in folder.glob("*.bak")], [])


class Scripts(unittest.TestCase):
    @unittest.skipUnless((ROOT / ".git").exists() and shutil.which("git"), "needs a git clone")
    def test_shell_scripts_are_executable_in_git(self):
        out = run("git", "-C", str(ROOT), "ls-files", "-s", "--", "*.sh").stdout.splitlines()
        self.assertTrue(out)
        self.assertEqual([line for line in out if not line.startswith("100755 ")], [])


class PowerShell(unittest.TestCase):
    SCRIPT = f". '{ROOT / 'windows' / 'powershell-colors.ps1'}'; "

    def ps(self, exe, code):
        if not shutil.which(exe):
            self.skipTest(f"needs {exe}")
        return run(exe, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", code)

    def prompt(self, code):
        out = self.ps("pwsh", self.SCRIPT + code + "; [Console]::Write((prompt))")
        self.assertEqual(out.stderr, "")
        return re.sub(r"\x1b\[[\d;]*m", "", out.stdout)

    def test_old_psreadline_gets_every_other_color(self):
        code = "Import-Module PSReadLine -RequiredVersion 2.0.0 -ErrorAction Stop; "
        if self.ps("powershell", code).returncode:
            self.skipTest("needs PSReadLine 2.0.0")
        out = self.ps("powershell", code + self.SCRIPT + "$o = Get-PSReadLineOption; "
                      "foreach ($n in 'Comment','Operator','Member','Command') { $o.\"${n}Color\".Substring(1) }")
        self.assertEqual(out.stderr, "")
        self.assertEqual(out.stdout.split(), ["[38;2;130;174;224m", "[38;2;230;184;224m", "[38;2;178;220;181m", "[38;2;127;201;196m"])

    def test_new_psreadline_gets_the_prediction_color(self):
        out = self.ps("pwsh", self.SCRIPT + "(Get-PSReadLineOption).InlinePredictionColor.Substring(1)")
        self.assertEqual(out.stdout.strip(), "[38;2;111;138;144m")

    def test_prompt_shortens_only_the_home_folder(self):
        fake = "function Get-Path($p) { Set-Variable PWD ([pscustomobject]@{ Path = $p }) -Scope Global -Force }; Get-Path "
        self.assertIn("~ >", self.prompt(fake + "$HOME"))
        self.assertRegex(self.prompt(fake + "(Join-Path $HOME 'code')"), r"~[\\/]code >")
        self.assertNotIn("~", self.prompt(fake + '"$HOME-backup"'))

    def test_prompt_survives_a_variable_named_e(self):
        self.assertNotIn("x[", self.prompt("$e = 'x'"))


if __name__ == "__main__":
    unittest.main()
