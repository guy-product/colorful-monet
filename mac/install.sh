#!/bin/sh
# Colorful Monet for the Mac: Ghostty/cmux theme, Claude Code ANSI theme, zsh colors.
# Safe to run more than once. Every file it changes is backed up first
# as <file>.<timestamp>.bak next to the original.

set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
TS=$(date +%Y%m%d-%H%M%S)
# Pick the palette: sh install.sh <name>. rouen-cathedral is the default.
# Soft dark: water-lilies impression-sunrise poppies houses-of-parliament rouen-cathedral
#   wisteria japanese-footbridge haystacks
# Soft light: giverny woman-with-a-parasol
# Neon: neon neon-dim neon-light
# The light ones (giverny, woman-with-a-parasol, neon-light) set Claude Code
# theme light-ansi; the rest set dark-ansi.
CLAUDE_THEME=dark-ansi
CLAUDE_THEME_LABEL="Dark mode"
THEME_NAME=${1:-rouen-cathedral}
case "$THEME_NAME" in
  water-lilies|impression-sunrise|poppies|houses-of-parliament|wisteria|japanese-footbridge|haystacks|rouen-cathedral|neon|neon-dim) ;;
  giverny|woman-with-a-parasol|neon-light) CLAUDE_THEME=light-ansi; CLAUDE_THEME_LABEL="Light mode" ;;
  *)
    echo "Usage: sh install.sh [name]" >&2
    echo "  soft dark:  water-lilies, impression-sunrise, poppies, houses-of-parliament, wisteria, japanese-footbridge, haystacks, rouen-cathedral (default)" >&2
    echo "  soft light: giverny, woman-with-a-parasol" >&2
    echo "  neon:       neon, neon-dim, neon-light" >&2
    exit 2 ;;
esac
THEME_SRC="$SCRIPT_DIR/ghostty/$THEME_NAME"

GHOSTTY_DIR="$HOME/.config/ghostty"
GHOSTTY_CONFIG="$GHOSTTY_DIR/config"
GHOSTTY_THEMES="$GHOSTTY_DIR/themes"
# Ghostty on macOS loads these after the config above, so their lines win.
GHOSTTY_MAC_DIR="$HOME/Library/Application Support/com.mitchellh.ghostty"
# The settings the theme file sets; the same line in a config overrides the theme.
COLOR_KEYS="palette|background|foreground|cursor-color|selection-background|selection-foreground"
CLAUDE_SETTINGS="$HOME/.claude/settings.json"
CMUX_CONFIG="$HOME/.config/cmux/cmux.json"
ZSHRC="$HOME/.zshrc"
MARK_BEGIN="# >>> colorful-monet >>>"
MARK_END="# <<< colorful-monet <<<"

say() { printf '%s\n' "$*"; }

backup() {
  if [ -f "$1" ]; then
    cp -p "$1" "$1.$TS.bak"
    say "  backup: $1.$TS.bak"
  fi
}

have_python() {
  command -v python3 >/dev/null 2>&1 && python3 -c 'import json' >/dev/null 2>&1
}

if [ ! -f "$THEME_SRC" ]; then
  say "Theme file not found: $THEME_SRC" >&2
  exit 1
fi

# 1. Ghostty theme file ------------------------------------------------------
say "Ghostty theme"
mkdir -p "$GHOSTTY_THEMES"
if [ -f "$GHOSTTY_THEMES/$THEME_NAME" ] && cmp -s "$THEME_SRC" "$GHOSTTY_THEMES/$THEME_NAME"; then
  say "  unchanged: $GHOSTTY_THEMES/$THEME_NAME"
else
  backup "$GHOSTTY_THEMES/$THEME_NAME"
  cp "$THEME_SRC" "$GHOSTTY_THEMES/$THEME_NAME"
  say "  copied: $GHOSTTY_THEMES/$THEME_NAME"
fi

# 2. Ghostty config: theme line, old color lines commented out ----------------
say "Ghostty config"
mkdir -p "$GHOSTTY_DIR"
[ -f "$GHOSTTY_CONFIG" ] || : > "$GHOSTTY_CONFIG"
TMP_CFG=$(mktemp "${TMPDIR:-/tmp}/colorful-monet-ghostty.XXXXXX")
awk -v theme="$THEME_NAME" -v color="^[[:space:]]*($COLOR_KEYS)[[:space:]]*=" '
  BEGIN { done = 0 }
  /^[[:space:]]*theme[[:space:]]*=/ {
    if (!done) { print "theme = " theme; done = 1 }
    else { print "# colorful-monet: replaced by the theme line above: " $0 }
    next
  }
  $0 ~ color {
    print "# colorful-monet: commented out so the theme colors win: " $0
    next
  }
  { print }
  END { if (!done) print "theme = " theme }
' "$GHOSTTY_CONFIG" > "$TMP_CFG"
if cmp -s "$GHOSTTY_CONFIG" "$TMP_CFG"; then
  say "  unchanged: $GHOSTTY_CONFIG already uses theme = $THEME_NAME"
  rm -f "$TMP_CFG"
else
  backup "$GHOSTTY_CONFIG"
  cat "$TMP_CFG" > "$GHOSTTY_CONFIG"
  rm -f "$TMP_CFG"
  say "  set: theme = $THEME_NAME (old color lines commented out, marked colorful-monet)"
fi
for f in "$GHOSTTY_MAC_DIR/config.ghostty" "$GHOSTTY_MAC_DIR/config"; do
  if [ -f "$f" ] && grep -Eq "^[[:space:]]*(theme|$COLOR_KEYS)[[:space:]]*=" "$f"; then
    say "  warning: $f has theme or color lines. Ghostty loads it last, so they override $THEME_NAME. Not changed; remove these lines by hand:"
    grep -E "^[[:space:]]*(theme|$COLOR_KEYS)[[:space:]]*=" "$f" | sed 's/^/    /'
  fi
done

# 3. Claude Code settings: "theme": "dark-ansi" (light-ansi for the light palettes) ------
say "Claude Code settings"
if have_python; then
  mkdir -p "$(dirname "$CLAUDE_SETTINGS")"
  if [ -f "$CLAUDE_SETTINGS" ] && python3 - "$CLAUDE_SETTINGS" "$CLAUDE_THEME" 2>/dev/null <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    data = json.load(f)
sys.exit(0 if isinstance(data, dict) and data.get("theme") == sys.argv[2] else 1)
PY
  then
    say "  unchanged: theme is already $CLAUDE_THEME"
  else
    backup "$CLAUDE_SETTINGS"
    if python3 - "$CLAUDE_SETTINGS" "$CLAUDE_THEME" 2>/dev/null <<'PY'
import json, os, sys
path = os.path.realpath(sys.argv[1])  # write through a symlink, don't replace it
data = {}
if os.path.exists(path) and os.path.getsize(path) > 0:
    with open(path) as f:
        data = json.load(f)
if not isinstance(data, dict):
    sys.exit("settings.json is not a JSON object")
data["theme"] = sys.argv[2]
tmp = path + ".colorful-monet.tmp"
with open(tmp, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
PY
    then
      say "  set: \"theme\": \"$CLAUDE_THEME\" in $CLAUDE_SETTINGS"
    else
      say "  skipped: could not parse $CLAUDE_SETTINGS; set \"theme\": \"$CLAUDE_THEME\" by hand or with /config"
    fi
  fi
else
  say "  skipped: python3 not available; set the theme with /config in Claude Code ($CLAUDE_THEME_LABEL, ANSI colors only)"
fi

# 4. cmux font magnification: only if missing --------------------------------
say "cmux font size"
if have_python; then
  if python3 - "$CMUX_CONFIG" 2>/dev/null <<'PY'
import json, os, sys
path = sys.argv[1]
if not os.path.exists(path):
    sys.exit(1)
with open(path) as f:
    data = json.load(f)
app = data.get("app") if isinstance(data, dict) else None
sys.exit(0 if isinstance(app, dict) and "globalFontMagnification" in app else 1)
PY
  then
    say "  unchanged: app.globalFontMagnification already set"
  else
    mkdir -p "$(dirname "$CMUX_CONFIG")"
    backup "$CMUX_CONFIG"
    if python3 - "$CMUX_CONFIG" 2>/dev/null <<'PY'
import json, os, sys
path = os.path.realpath(sys.argv[1])  # write through a symlink, don't replace it
data = {}
if os.path.exists(path) and os.path.getsize(path) > 0:
    with open(path) as f:
        data = json.load(f)
if not isinstance(data, dict):
    sys.exit("cmux.json is not a JSON object")
app = data.get("app")
if not isinstance(app, dict):
    app = {}
    data["app"] = app
app["globalFontMagnification"] = 130
tmp = path + ".colorful-monet.tmp"
with open(tmp, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
PY
    then
      say "  set: app.globalFontMagnification = 130 in $CMUX_CONFIG"
    else
      say "  skipped: could not parse $CMUX_CONFIG"
    fi
  fi
else
  say "  skipped: python3 not available"
fi

zsh_block() {
  cat <<'ZSH'

# >>> colorful-monet >>>
# Added by colorful-monet (mac/install.sh). Remove this block to undo.
export CLICOLOR=1
# dirs bold cyan, links magenta, executables bold green
export LSCOLORS=GxFxcxdxCxegedabagacad
# user in pink, path in cyan, prompt sign green after success, red after failure
PROMPT='%B%F{13}%n%f%b %B%F{14}%~%f%b %(?.%F{10}.%F{9})%#%f '

for _cm_prefix in "${HOMEBREW_PREFIX:-}" /opt/homebrew /usr/local; do
  if [ -n "$_cm_prefix" ] && [ -r "$_cm_prefix/share/zsh-autosuggestions/zsh-autosuggestions.zsh" ]; then
    ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=@12@'
    source "$_cm_prefix/share/zsh-autosuggestions/zsh-autosuggestions.zsh"
    break
  fi
done
for _cm_prefix in "${HOMEBREW_PREFIX:-}" /opt/homebrew /usr/local; do
  if [ -n "$_cm_prefix" ] && [ -r "$_cm_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh" ]; then
    source "$_cm_prefix/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
    typeset -gA ZSH_HIGHLIGHT_STYLES
    ZSH_HIGHLIGHT_STYLES[command]='fg=@2@,bold'
    ZSH_HIGHLIGHT_STYLES[builtin]='fg=@10@,bold'
    ZSH_HIGHLIGHT_STYLES[alias]='fg=@2@,bold'
    ZSH_HIGHLIGHT_STYLES[function]='fg=@10@,bold'
    ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=@5@,bold'
    ZSH_HIGHLIGHT_STYLES[precommand]='fg=@13@,underline'
    ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=@1@,bold'
    ZSH_HIGHLIGHT_STYLES[path]='fg=@6@,underline'
    ZSH_HIGHLIGHT_STYLES[globbing]='fg=@14@'
    ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=@4@'
    ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=@12@'
    ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=@3@'
    ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=@11@'
    ZSH_HIGHLIGHT_STYLES[dollar-quoted-argument]='fg=@11@'
    ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=@9@'
    ZSH_HIGHLIGHT_STYLES[redirection]='fg=@9@'
    ZSH_HIGHLIGHT_STYLES[comment]='fg=@12@'
    break
  fi
done
unset _cm_prefix
# <<< colorful-monet <<<
ZSH
}

# The zsh highlight colors are the chosen palette's own colors: each @N@ in the
# block becomes palette slot N, read from the theme file.
palette_hex() {
  awk '/^palette = [0-9]+=#/ { split($3, kv, "="); printf "s/@%s@/%s/g\n", kv[1], kv[2] }' "$THEME_SRC" > "$TMP_SED"
  sed -f "$TMP_SED"
}

# 5. zsh colors ---------------------------------------------------------------
say "zsh"
if [ -f "$ZSHRC" ] && grep -qF "$MARK_BEGIN" "$ZSHRC"; then
  say "  unchanged: colorful-monet block already in $ZSHRC"
else
  backup "$ZSHRC"
  TMP_SED=$(mktemp "${TMPDIR:-/tmp}/colorful-monet-sed.XXXXXX")
  zsh_block | palette_hex >> "$ZSHRC"
  rm -f "$TMP_SED"
  say "  added: colorful-monet block to $ZSHRC (open a new tab or run: source ~/.zshrc)"
fi

# 6. Reload cmux --------------------------------------------------------------
say "cmux"
if command -v cmux >/dev/null 2>&1; then
  if cmux reload-config; then
    say "  reloaded: cmux reload-config"
  else
    say "  cmux reload-config failed; restart cmux to see the theme"
  fi
else
  say "  cmux CLI not on PATH; run cmux reload-config from a cmux tab, or restart cmux"
fi

say "Done. In Claude Code, check /config shows $CLAUDE_THEME_LABEL (ANSI colors only)."
