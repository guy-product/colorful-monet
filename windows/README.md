# Windows setup

## wmux

1. Back up `~/.wmux/config.toml`
2. Paste [`wmux-config.toml`](wmux-config.toml) at the end of it: all 13 palettes
3. Run `wmux reload-config`

Rouen Cathedral is the default. Switch a pane with `wmux set-color-scheme "Haystacks"`, or change `default =` for every new pane.

- Soft dark: Water Lilies, Impression Sunrise, Poppies, Houses of Parliament, Wisteria, Japanese Footbridge, Haystacks, Rouen Cathedral
- Soft light: Giverny, Woman with a Parasol
- Neon: Neon, Neon Dim, Neon Light

Windows Terminal instead: [`../terminals/README.md`](../terminals/README.md).

## Claude Code

In `/config`, pick "Dark mode (ANSI colors only)", or "Light mode (ANSI colors only)" with Giverny, Woman with a Parasol or Neon Light. The mod reads that and darkens its frames for light.

## Extras

- PowerShell colors (Water Lilies): add `. <path>\powershell-colors.ps1` to your PowerShell profile (`notepad $PROFILE`)
- Status line, model, folder and git branch in color: copy `statusline.sh` to `~/.claude/` and set `"statusLine": {"type": "command", "command": "bash ~/.claude/statusline.sh"}` in `~/.claude/settings.json`. Needs Git Bash and jq

To undo, restore your backup and remove the lines you added.
