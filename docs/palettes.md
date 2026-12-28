# Pick your palette

Needs Claude Code 2.1.341 or later; in a session that is already open, run `/reload-plugins`. The frames are soft by default; for neon, set `colorful-monet.style` to `neon` in `/config`.

The mod works with any terminal colors. For the full look, set a palette in your terminal and pick "Dark mode (ANSI colors only)" in Claude Code's `/config` ("Light mode (ANSI colors only)" with a light one).

| Soft dark | Soft light | Neon |
| --- | --- | --- |
| Rouen Cathedral (default), Water Lilies, Impression Sunrise, Poppies, Haystacks, and near black: Houses of Parliament, Wisteria, Japanese Footbridge | Giverny, Woman with a Parasol | Neon, Neon Dim, Neon Light |

- Mac, Ghostty or cmux: `sh mac/install.sh` for Rouen Cathedral, or add a name like `poppies`. It backs up every file it changes
- wmux on Windows: [windows/README.md](../windows/README.md)
- Windows Terminal, iTerm2, VS Code, kitty, Alacritty: [terminals/README.md](../terminals/README.md)

Your terminal isn't here? [Open an issue](https://github.com/guy-product/colorful-monet/issues) and I'll add it, or ask Claude: "set up my terminal with the Rouen Cathedral palette from colorful-monet's palette.json".

## More

- The reply style the mod adds: [reply-style.md](../reply-style.md)
- Your own colors: edit `palette.json`, then run `python3 build.py` (Windows: `py build.py`) in `terminals/`. It also updates the Mac installer's themes and `windows/wmux-config.toml`; run the installer or paste the config again to apply them
- Remove it: `claude plugin uninstall colorful-monet`
