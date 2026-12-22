"""Side by side: the Neon palettes and the softer Colorful Monet candidates.

Run: py build_monet.py   (or python3 build_monet.py; writes monet.html next to this file)
"""
import importlib.util, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("g", HERE.parent / "preview" / "build_gallery.py")
g = importlib.util.module_from_spec(spec)
argv, sys.argv = sys.argv, [sys.argv[0]]
html_text = (HERE.parent / "preview" / "gallery.html").read_text(encoding="utf-8")
spec.loader.exec_module(g)  # rewrites preview/gallery.html; restored below
(HERE.parent / "preview" / "gallery.html").write_text(html_text, encoding="utf-8", newline="\n")
style = re.search(r"<style>(.*?)</style>", html_text, re.S).group(1)

cards = []
neon = [g.card(n.replace("Claude ", ""), t, "neon", "neon") for n, t in g.ours() if "Neon" in n]
for c in json.loads((HERE / "candidates.json").read_text(encoding="utf-8"))["candidates"]:
    t = {"background": c["background"], "foreground": c["foreground"],
         "palette": {i: v for i, v in enumerate(c["palette"])}}
    cards.append(g.card(c["name"], t, "soft").replace("</h2>", f'</h2><p style="margin:-4px 0 10px;opacity:.75;font:14px system-ui">{c["after"]}</p>', 1))
soft_count = len(cards)
cards += neon
page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Colorful Monet</title><style>{style}</style></head><body>
<h1>Colorful Monet: Neon and soft</h1><p class="lead">{soft_count} soft palettes after Monet paintings, then the Neon ones. Frames are the mod's colors, the same on every palette: its default soft style, or its neon style on the Neon ones. Demo data only.</p>
<div class="grid">{"".join(cards)}</div></body></html>'''
(HERE / "monet.html").write_text(page, encoding="utf-8", newline="\n")
print("wrote monet.html with", len(cards), "palettes")
