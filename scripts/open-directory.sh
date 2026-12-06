#!/usr/bin/env bash
set -eu

directory="${1:?tmux-od requires a directory}"
explorer="$(tmux show-option -gqv @od-explorer)"
explorer="${explorer:-thunar}"

if ! command -v -- "$explorer" >/dev/null 2>&1; then
    tmux display-message 'tmux-od: explorador indisponível; confira @od-explorer.'
    exit 1
fi

if ! "$explorer" -- "$directory" >/dev/null 2>&1; then
    tmux display-message 'tmux-od: não foi possível abrir o diretório.'
    exit 1
fi
