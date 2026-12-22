# Colorful Monet for any terminal

All files here come from `../palette.json`. Rebuild them with `py -I build.py` (or `python3 -I build.py`), which also rebuilds `../mac/ghostty` and `../windows/wmux-config.toml`.

Thirteen palettes. Rouen Cathedral is the default.

Soft dark:

- `water-lilies` / "Water Lilies"
- `impression-sunrise` / "Impression Sunrise"
- `poppies` / "Poppies"
- `houses-of-parliament` / "Houses of Parliament"
- `wisteria` / "Wisteria"
- `japanese-footbridge` / "Japanese Footbridge"
- `haystacks` / "Haystacks"
- `rouen-cathedral` / "Rouen Cathedral" (default)

Soft light:

- `giverny` / "Giverny"
- `woman-with-a-parasol` / "Woman with a Parasol"

Neon:

- `neon` / "Neon": black background, bright neon
- `neon-dim` / "Neon Dim": neon on a softer dark grey
- `neon-light` / "Neon Light": darker neon on near-white

The steps below name Water Lilies; use another slug and name for the others.

- **Ghostty / cmux:** copy `ghostty/water-lilies` to `~/.config/ghostty/themes/` and set `theme = water-lilies` in the Ghostty config.
- **wmux:** copy `wmux/Water Lilies.theme` to wmux's `resources/themes` folder and pick "Water Lilies" in wmux's theme setting.
- **Windows Terminal:** paste `windows-terminal/water-lilies.json` into the `schemes` array of `settings.json` and set `"colorScheme": "Water Lilies"` on the profile.
- **iTerm2:** double-click `iterm2/Water Lilies.itermcolors` (or Settings > Profiles > Colors > Color Presets > Import) and pick "Water Lilies" in Color Presets.
- **VS Code:** merge `vscode/water-lilies-settings-snippet.json` into your user `settings.json`; the `workbench.colorCustomizations` block applies it.
- **kitty:** copy `kitty/water-lilies.conf` to `~/.config/kitty/` and add `include water-lilies.conf` to `kitty.conf`.
- **Alacritty:** copy `alacritty/water-lilies.toml` to `~/.config/alacritty/` and add `import = ["~/.config/alacritty/water-lilies.toml"]` under `[general]` in `alacritty.toml`.

## Claude Code

Set Claude Code's theme in `/config`, so it draws with the terminal palette above instead of its own colors:

- Giverny, Woman with a Parasol and Neon Light: `light-ansi` (Light mode, ANSI colors only).
- All others: `dark-ansi` (Dark mode, ANSI colors only).

Slot 8 (bright black) is the background Claude Code draws behind your prompts. On the dark palettes it is a dark shade with light text; on the light palettes it is a light shade with dark text. Keep that if you change a palette.
