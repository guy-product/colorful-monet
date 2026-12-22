# Colorful Monet

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Makes Claude Code colorful, so it's not all grey and you never miss a question Claude is waiting on. A homage to Claude Monet: the palettes are named after his paintings.

- Questions Claude asks you get a frame, and a band above your prompt says it's waiting on you
- Permission prompts get a red "NEEDS YOUR OK" frame with the tool's name
- Code blocks get a frame by kind: diff, yaml, ini, json, sql and shell each have their own color
- Replies come out colorful: status as green and red diffs, facts as yaml, options as ini
- 13 palettes, soft or neon, dark or light, for Windows and Mac in any terminal

## See it

| Rouen Cathedral (default) | Water Lilies | Houses of Parliament |
| --- | --- | --- |
| ![Rouen Cathedral](docs/images/rouen-cathedral.png) | ![Water Lilies](docs/images/water-lilies.png) | ![Houses of Parliament](docs/images/houses-of-parliament.png) |

| Giverny | Neon |
| --- | --- |
| ![Giverny](docs/images/giverny.png) | ![Neon](docs/images/neon.png) |

All 13 side by side: open `monet/monet.html`.

## Try it (1 minute)

Needs Claude Code 2.1.341 or later.

```bash
claude plugin install colorful-monet --marketplace guyproductmanagement-lab/colorful-monet
```

If a session is already open, run `/reload-plugins` in it. The frames are soft by default; for neon, set `colorful-monet.style` to `neon` in `/config`.

## Pick your palette

The mod works with any terminal colors. For the full look, set a palette in your terminal and pick "Dark mode (ANSI colors only)" in Claude Code's `/config` ("Light mode (ANSI colors only)" with a light one).

| Soft dark | Soft light | Neon |
| --- | --- | --- |
| Rouen Cathedral (default), Water Lilies, Impression Sunrise, Poppies, Haystacks, and near black: Houses of Parliament, Wisteria, Japanese Footbridge | Giverny, Woman with a Parasol | Neon, Neon Dim, Neon Light |

- Mac, Ghostty or cmux: `sh mac/install.sh` for Rouen Cathedral, or add a name like `poppies`. It backs up every file it changes
- wmux on Windows: [windows/README.md](windows/README.md)
- Windows Terminal, iTerm2, VS Code, kitty, Alacritty: [terminals/README.md](terminals/README.md)

Your terminal isn't here? [Open an issue](https://github.com/guyproductmanagement-lab/colorful-monet/issues) and I'll add it, or ask Claude: "set up my terminal with the Rouen Cathedral palette from colorful-monet's palette.json".

## More

- The reply style the mod adds: [reply-style.md](reply-style.md)
- Your own colors: edit `palette.json`, then run `python3 build.py` (Windows: `py build.py`) in `terminals/`. It also updates the Mac installer's themes and `windows/wmux-config.toml`; run the installer or paste the config again to apply them
- Remove it: `claude plugin uninstall colorful-monet`
