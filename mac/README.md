# Colorful Monet for the Mac

Soft colors for Claude Code sessions in cmux (Ghostty-based), after Monet's paintings. Rouen Cathedral is the default; the brighter Neon set is an option.

## Run

```sh
sh mac/install.sh            # Rouen Cathedral (default)
sh mac/install.sh <name>     # any palette below
```

- Soft dark: `water-lilies`, `impression-sunrise`, `poppies`, `houses-of-parliament`, `wisteria`, `japanese-footbridge`, `haystacks`, `rouen-cathedral`
- Soft light: `giverny`, `woman-with-a-parasol`
- Neon: `neon` (black), `neon-dim` (dark grey), `neon-light` (near-white)

The light ones (`giverny`, `woman-with-a-parasol`, `neon-light`) set Claude Code theme `light-ansi`; the rest `dark-ansi`.

## What it changes

- `~/.config/ghostty/themes/<name>`: the theme file, made from `../palette.json`.
- `~/.config/ghostty/config`: sets `theme = <name>`. Old `palette`, `background`, `foreground`, `cursor-color`, `selection-background` and `selection-foreground` lines are commented out with a `colorful-monet` marker, not deleted, because they would override the theme.
- `~/Library/Application Support/com.mitchellh.ghostty/` (`config.ghostty` or `config`): never changed. Ghostty loads it last, so if it has a theme or color line, the installer warns and lists the lines to remove by hand.
- `~/.claude/settings.json`: `"theme": "dark-ansi"`, or `"light-ansi"` for the light palettes.
- `~/.config/cmux/cmux.json`: `app.globalFontMagnification` 130, only if missing.
- `~/.zshrc`: one marked block (`# >>> colorful-monet >>>`) with `CLICOLOR`, `LSCOLORS`, a colored prompt and brew's zsh-autosuggestions and zsh-syntax-highlighting if installed, in the chosen palette's colors. The block is added once: to switch palettes, delete it first.
- Runs `cmux reload-config` if `cmux` exists.

Running it again changes nothing already set. The JSON steps need `python3`; without it they are skipped and say so.

## Undo

Every changed file is backed up first as `<file>.<timestamp>.bak` next to it. Copy the backup back, for example:

```sh
cp ~/.config/ghostty/config.20261209-120000.bak ~/.config/ghostty/config
cmux reload-config
```

For `~/.zshrc` you can also delete the block between the `colorful-monet` markers.

## The mod

The mod in `../mod/colorful-monet` is separate. Install it with `claude plugin install colorful-monet --marketplace guyproductmanagement-lab/colorful-monet`. To try this copy for one session, from the repo root: `claude --plugin-dir mod/colorful-monet`.
