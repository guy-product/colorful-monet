"""Gallery: every wmux theme plus the Colorful Monet palettes, each as a mock Claude Code session.

Run: py build_gallery.py [themes folder]   (or python3 build_gallery.py)
With a folder of Ghostty-format .theme files (wmux keeps them in its install
folder under resources/themes), every theme there is added next to the Neon ones.
Writes gallery.html next to this file.
"""
import json, sys, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEMES = Path(sys.argv[1]) if len(sys.argv) > 1 else None

def parse(text):
    t = {"palette": {}}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = [x.strip() for x in line.split("=", 1)]
        if k == "palette":
            i, c = v.split("=", 1)
            t["palette"][int(i)] = c.strip()
        else:
            t[k] = v
    return t

def ours():
    p = json.loads((HERE.parent / "palette.json").read_text(encoding="utf-8"))
    base = {"background": p["background"], "foreground": p["foreground"],
            "palette": {int(k): v for k, v in p["palette"].items()}}
    yield p["name"], base
    for v in p.get("variants", {}).values():
        t = {"background": v.get("background", base["background"]),
             "foreground": v.get("foreground", base["foreground"]),
             "palette": {**base["palette"], **{int(k): c for k, c in v.get("palette", {}).items()}}}
        yield v["name"], t

def lum(h):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

# The mod's own frame colors, from mod/colorful-monet/hooks/register.tsx. They
# don't follow the terminal palette; the mod's default style is soft.
FRAMES = {
    "soft": {"dark": dict(diff="#94c99b", yaml="#7fc9c4", mag="#d79bd0", cyan="#7fc9c4", red="#e3797f", yel="#e8cf86"),
             "light": dict(diff="#3f7a43", yaml="#2b7470", mag="#8d4a8e", cyan="#2b7470", red="#b0413e", yel="#8a6514")},
    "neon": {"dark": dict(diff="#39ff14", yaml="#00f0ff", mag="#ff2bd6", cyan="#00f0ff", red="#ff3b5c", yel="#ffe600"),
             "light": dict(diff="#0a8000", yaml="#007b88", mag="#c2009c", cyan="#007b88", red="#d0103f", yel="#8f6800")},
}

def card(name, t, mine, style="soft"):
    P = t["palette"]; bg = t.get("background", "#000"); fg = t.get("foreground", "#fff")
    c = lambda i: P.get(i, fg)
    light = lum(bg) > 0.4
    # The mod draws darker frames when Claude Code runs a light theme.
    F = FRAMES[style]["light" if light else "dark"]
    sw = "".join(f'<i style="background:{c(i)}" title="{i}: {c(i)}"></i>' for i in range(16))
    e = html.escape
    tag = ('<b class="mine">' + (mine if isinstance(mine, str) else 'colorful-monet') + '</b>') if mine else ""
    return f'''<section class="card" style="background:{bg};color:{fg}">
<h2>{e(name)} {tag}<small>{'light' if light else 'dark'} · {bg}</small></h2>
<div class="sw">{sw}</div>
<div class="prompt" style="background:{c(8)};color:{fg}">&gt; how did the build go?</div>
<div class="h" style="color:{c(5)}">## Build status</div>
<pre style="border-color:{F['diff']}"><span style="color:{c(6)}">@@ checks @@</span>
<span style="color:{c(2)}">+ Unit tests: 214 passed</span>
<span style="color:{c(3)}">! Docs build: still running</span>
<span style="color:{c(1)}">- Lint: 3 errors in api.ts</span></pre>
<pre style="border-color:{F['yaml']}"><span style="color:{c(4)}">tests_passed</span>: <span style="color:{c(3)}">214</span>
<span style="color:{c(4)}">branch</span>: <span style="color:{c(2)}">"release-1.2"</span>
<span style="color:{c(4)}">deployed</span>: <span style="color:{c(5)}">true</span>  <span style="color:{c(7)};opacity:.6"># demo data</span></pre>
<p>Plain text looks like this: the build took 4 minutes and two jobs are still in the queue.</p>
<p>Files like <code style="color:{c(6)}">palette.json</code>, counts like <code style="color:{c(3)}">18</code>.</p>
<div class="q" style="border-color:{F['mag']};color:{F['mag']}"><span>? QUESTION FOR YOU</span> <span style="color:{F['cyan']}">1 question</span></div>
<div class="q" style="border-color:{F['red']};color:{F['red']}"><span>! NEEDS YOUR OK</span> <span style="color:{F['yel']}">Bash</span></div>
<div class="band"><span style="color:{F['mag']}">&gt;&gt; </span><span style="color:{F['cyan']}">Claude is waiting on you</span><span style="color:{F['yel']};font-weight:400"> : answer the question above </span><span style="color:{F['mag']}">&lt;&lt;</span></div>
</section>'''

cards = [card(n, t, True, "neon" if "Neon" in n else "soft") for n, t in ours()]
for f in (sorted(THEMES.glob("*.theme")) if THEMES else []):
    cards.append(card(f.stem, parse(f.read_text(encoding="utf-8")), False))

page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Terminal color schemes</title>
<style>
body{{margin:0;padding:24px;background:#f4f4f7;font:16px system-ui,sans-serif;color:#222}}
h1{{font-size:26px;margin:0 0 6px}} .lead{{margin:0 0 20px;color:#555}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:18px}}
.card{{border-radius:12px;padding:16px 18px;font:15px Consolas,"Cascadia Mono",monospace;box-shadow:0 2px 10px #0002}}
.card h2{{font:600 18px system-ui,sans-serif;margin:0 0 10px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}}
.card h2 small{{font-weight:400;opacity:.7;font-size:13px;margin-left:auto}}
.mine{{font-size:11px;background:#ff2bd6;color:#fff;padding:2px 7px;border-radius:9px}}
.sw{{display:grid;grid-template-columns:repeat(16,1fr);height:16px;border-radius:4px;overflow:hidden;margin-bottom:12px}} .sw i{{display:block}}
.prompt{{padding:4px 8px;border-radius:4px;margin-bottom:8px}}
.h{{font-weight:700;margin:6px 0}}
pre{{margin:8px 0;padding:8px 10px;border:1.5px solid;border-radius:8px;white-space:pre-wrap;font:inherit}}
code{{font:inherit}} p{{margin:8px 0}}
.q{{border:1.5px solid;border-radius:8px;padding:6px 10px;font-weight:700;margin-top:10px}} .band{{margin-top:12px;font-weight:700}}
</style></head><body>
<h1>Terminal color schemes</h1>
<p class="lead">{len(cards)} schemes, each drawing the same mock Claude session. The text uses the scheme's own colors; the frames are Colorful Monet's colors: its default soft style, or its neon style on the Neon palettes. Demo data only. Other themes are shown for comparison and belong to their authors.</p>
<div class="grid">{"".join(cards)}</div></body></html>'''
(HERE / "gallery.html").write_text(page, encoding="utf-8", newline="\n")
print("wrote gallery.html with", len(cards), "schemes")
