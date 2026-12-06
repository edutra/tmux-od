#!/usr/bin/env bash
set -eu

plugin_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
printf -v opener '%q' "$plugin_dir/scripts/open-directory.sh"

tmux bind-key o switch-client -T tmux-od
tmux bind-key -T tmux-od d run-shell -b "$opener #{q:pane_current_path}"
tmux bind-key -T tmux-od o select-pane -t :.+
tmux bind-key -T tmux-od Escape switch-client -T root
tmux bind-key -T tmux-od Any switch-client -T root
