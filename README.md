# tmux-od

Press **prefix → o → d** to open a graphical file manager in the active pane’s current directory. If you change directories with `cd`, the next invocation opens the new directory. The default prefix is **Ctrl+b**, and the default file manager is Thunar.

## Requirements

Use Linux with a graphical session accessible to the tmux server, tmux 3.2 or later, and Bash. Install Thunar or another file manager that accepts `-- DIRECTORY`. When you connect over SSH, the file manager opens on the server’s machine.

## Installation with TPM

Add this line before [TPM](https://github.com/tmux-plugins/tpm) starts.

```tmux
set -g @plugin 'edutra/tmux-od'
```

Reload your configuration and press **prefix → I** (uppercase I).

## Manual installation

```sh
git clone https://github.com/edutra/tmux-od.git ~/.config/tmux/plugins/tmux-od
```

Add the following line at the end of your tmux configuration.

```tmux
run-shell '~/.config/tmux/plugins/tmux-od/od.tmux'
```

Reload the configuration using its path, for example with `tmux source-file ~/.config/tmux/tmux.conf`.

## Choosing a file manager

```tmux
set -g @od-explorer 'dolphin'
```

Set the option to a single executable name on your `PATH` or a full executable path, including paths with spaces. The plugin reads the option on each invocation and uses `thunar` when the option is unset or empty. Launch errors appear in the tmux message line.

## Shortcuts

| Sequence | Action |
| --- | --- |
| prefix → o → d | Open the active pane’s directory. |
| prefix → o → o | Select the next pane. |
| prefix → o → Escape | Cancel. |
| prefix → o → any unbound key | Discard the key and cancel. |

Normal key handling resumes after each action or cancellation.

## Removal

Remove the TPM declaration or the manual `run-shell` line. If tmux-of shares the key table, remove only the directory shortcut in the running server with `tmux unbind-key -T tmux-od d`. If tmux-od is the only plugin using the table, restore the default pane shortcut with these commands.

```sh
tmux unbind-key -a -T tmux-od
tmux bind-key o select-pane -t :.+
tmux set-option -gu @od-explorer
```

## Tests

```sh
bash -n od.tmux
bash -n scripts/open-directory.sh
python3 -B tests/test_plugin.py
```

The tests use an isolated tmux server and a simulated file manager.

## License

[MIT](LICENSE)
