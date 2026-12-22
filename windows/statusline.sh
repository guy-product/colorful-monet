#!/usr/bin/env bash
# Claude Code status line: model | folder | git branch
# Model color is picked per session (hash of session_id): stable within a session, different across sessions.
input=$(cat)
model=$(echo "$input" | jq -r '.model.display_name // "Claude"')
dir=$(echo "$input" | jq -r '.workspace.current_dir // .cwd // ""')
sid=$(echo "$input" | jq -r '.session_id // ""')
folder=${dir##*[/\\]}
branch=$(git -C "$dir" branch --show-current 2>/dev/null)

PALETTE=(196 202 208 214 220 154 46 48 51 39 33 63 99 135 171 207 201 160)
n=$(printf '%s' "$sid" | cksum | cut -d' ' -f1)
c=${PALETTE[$(( n % ${#PALETTE[@]} ))]}

C_MODEL="\033[1;38;5;${c}m"
C_DIR='\033[1;36m'     # bold cyan
C_GIT='\033[1;32m'     # bold green
C_SEP='\033[38;2;255;122;240m'  # pink
R='\033[0m'

out="${C_MODEL}${model}${R} ${C_SEP}|${R} ${C_DIR}${folder}${R}"
[ -n "$branch" ] && out="$out ${C_SEP}|${R} ${C_GIT}${branch}${R}"
printf '%b' "$out"
