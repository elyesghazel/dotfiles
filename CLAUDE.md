# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

Arch Linux dotfiles managed with **GNU Stow**. Each top-level directory is a stow package that symlinks into `$HOME`. The repo targets two environments: full Hyprland desktop (Arch) and headless CLI (WSL).

## Key commands

```bash
# Apply a package (symlink into ~/)
stow <package>             # e.g. stow hypr, stow waybar

# Remove a package's symlinks
stow -D <package>

# Sync dotfiles to git (updates package lists, commits, pushes)
dotsync                    # fish function — run inside a fish shell

# Update package tracking lists
./packages/update.sh update   # exports pacman -Qqen / -Qqem to packages/*.txt
./packages/update.sh diff     # shows what's installed but untracked and vice versa
# packages/exclude.txt — regexes kept out of the shared lists (NVIDIA drivers)

# Full system update (pacman + AUR + pnpm + dotsync)
update_all                 # fish function

# Reload configs without restarting
hyprctl reload             # Hyprland
pkill waybar; waybar &     # Waybar
```

## Repo structure

```
dotfiles/
├── hypr/        → ~/.config/hypr/
├── waybar/      → ~/.config/waybar/
├── kitty/       → ~/.config/kitty/
├── yazi/        → ~/.config/yazi/
├── zunder/      → ~/.config/zunder/  (config, favorites, plugins)
├── fish/        → ~/.config/fish/
├── dunst/       → ~/.config/dunst/
├── starship/    → ~/.config/starship/
├── vicinae/     → ~/.config/vicinae/
├── nwg-dock/    → ~/.config/nwg-dock-hyprland/
├── spicetify/   → ~/.config/spicetify/
├── claude/      → ~/.claude/    (global CLAUDE.md, settings.json, skills/, bin/)
├── gopro/       → ~/.local/bin/, ~/.local/libexec/gopro/, ~/.config/
├── ssh/         → ~/.ssh/config.d/  (tailnet host aliases)
├── windows/     # zunder-on-Windows bridge, run from WSL (not stowed)
├── autoupdate/  # root timer for unattended upgrades (copied by setup.sh, not stowed)
└── packages/    # package lists and update script (not stowed)
```

The `claude` package holds the global Claude Code config. MCP servers are **not** a synced
file — they live in the gitignored `~/.claude.json` next to OAuth tokens and machine state,
and are rebuilt by `claude/.claude/bin/mcp-bootstrap.fish` from a gitignored
`~/.claude/secrets.fish`. Never commit `.claude.json`, `.credentials.json`,
`settings.local.json`, or session state.

`settings.json` is copy-synced rather than symlinked (Claude Code rewrites it atomically and
would clobber the link) — `claude/.stow-local-ignore` excludes it from stow, `install.sh`
copies it out and `dotsync` copies it back.

`install.sh` runs `stow` on the core packages and installs all packages from `packages/pacman.txt` and `packages/aur.txt`. `nwg-dock` and `spicetify` are not in the default stow run and must be stowed manually.

## Hyprland config (Lua)

The config was migrated from hyprlang to Lua. Entry point is `hypr/.config/hypr/hyprland.lua`, which loads modules from `conf/` in order:

```
monitor → autostart → cursor → environments → input →
general → decoration → animations → layouts → gestures →
misc → windowrules → binds → host
```

`conf/host.lua` contains laptop-specific overrides (eDP-1 monitor, Swiss keyboard layout, touchpad sensitivity). Edit this file for machine-specific changes rather than the shared modules.

Key Lua API used:
- `hl.config({...})` — set Hyprland config variables
- `hl.bind(...)` — keybindings
- `hl.gesture({...})` — touchpad gestures
- `hl.on("hyprland.start", fn)` — autostart
- `hl.exec_cmd(...)` — run a command

## Waybar

Config is in `waybar/.config/waybar/`. A flat full-width bar in the Perch UI style (Inter, Lucide icons,
neutral greys, colour only for state):
- **Left**: host chip (logo + workspace profile) + workspaces as a segmented control + mpris + taskbar + next event
- **Center**: clock
- **Right**: tray drawer (hover the chevron) + Claude usage (5h and week) + cpu + memory + controls

`config-profiles` (what Hyprland starts) includes `config` and overrides `group/host` and `group/spaces`.
Fonts ship in the package (`waybar/.local/share/fonts/waybar`), so after pulling on another machine run
`stow -R waybar && fc-cache -f` and restart Waybar, otherwise the icons show as wrong glyphs.
The Claude gauges and cpu/memory rings are SVGs in `gauges/`, picked by a `pNN` class in `style.css`;
the usage gauge sits in a fixed-width gap that `scripts/claude-usage` leaves in its text.
Colors come from `colors/colors.css` (symlinked to `colors.dark.css` or `colors.light.css`); both
palettes must define the same names. `reload_style_on_change` is on, so CSS edits apply live; config
edits still need `pkill waybar; waybar &`.

`scripts/gcal` is the Google Calendar agenda: the `custom/gcal` module next to the clock shows
the next event; clicking either runs `scripts/today-calendar` (the today app on its calendar page, the kitty
popup where the app is missing); `SUPER+K` opens a large
centered two-column overlay (`gcal toggle --big`). The popup also lists open Apple Reminders
(via `~/.local/bin/icloud`, cached 3 min in `~/.cache/waybar-gcal/reminders.json`): click
or enter opens the first `obsidian://` / `https://` link in an item, space or a click on
`○` completes a reminder. Hover uses kitty's OSC 22 pointer shape, so it needs kitty. It reads secret iCal
addresses from the untracked `~/.config/gcal/calendars` (`<name> <url>` per line, synced
as the `gcal-calendars` secrets item) and caches
the `.ics` files for 10 min in `~/.cache/waybar-gcal`. With the Lua config, `hyprctl dispatch`
takes an `hl.dsp.*` expression (`hyprctl dispatch 'hl.dsp.exec_cmd("cmd", { float = true })'`) —
the old `hyprctl dispatch exec '[float] cmd'` form fails silently from Waybar.

## Fish functions

Custom functions live in `fish/.config/fish/functions/`. Notable ones:

| Function | Purpose |
|----------|---------|
| `dotsync [subject]` | Commit, rebase onto origin, push anything unpushed; validates the Conventional Commits subject |
| `hconf [module]` | Quick-edit a hyprland conf module in nano |
| `npr` | Interactive new project (Swisscom / business / education paths) |
| `npu` | Create and push a new public GitHub repo |
| `update_all` | System-wide update (pacman → AUR → pnpm → dotsync) |
| `vpn [up\|down\|status]` | Toggle the WireGuard tunnel; bare `vpn` flips it |
| `remind [text] [@ when]` | Apple Reminders via pyicloud: bare lists, `--done <n>` completes |
| `icloud` | pyicloud CLI with the session in `~/.local/state/pyicloud` (not `/tmp`) |
| `wake [--status]` | Wake-on-LAN the home PC via the Pi (see `docs/wake-on-lan.md`) |
| `sleep-pc` | Power the home PC off over SSH |

`wg-quick@wg0` is deliberately **not** enabled at boot — `vpn` brings the tunnel up on
demand instead. `vpn status` reads `ip` rather than `wg show` so it never triggers a sudo
prompt; it only shows peer/handshake detail when the sudo timestamp is already valid.
Override the interface with `$WG_IFACE` or `vpn up <iface>`.

`remind` has vicinae front-ends in `vicinae/.local/share/vicinae/scripts/` ("Remind",
"Reminders"). pyicloud reads a naive `--due-date` as UTC, so `remind` always sends a local
offset from `date -d`.

`fish_variables` is **not** tracked. It holds per-machine universal variables — the
`fish_color_*` scheme, key bindings, `__fish_initialized` — so sharing it meant a fresh
`stow fish` replaced the local colour scheme with whichever machine committed last.
Set colours with `set -U` on each box; the file stays local everywhere.

Environment-specific fish config goes in `fish/.config/fish/host/arch.fish` or
`host/wsl.fish`, picked by the `$WSL_DISTRO_NAME` check in `config.fish`. They live
outside `conf.d/` on purpose: fish auto-sources every file in `conf.d/` regardless of
that check, so while they lived there both ran on every machine — the Arch box was
picking up WSL's `DOCKER_CONFIG`, `NODE_OPTIONS` and `nvm use latest`.

## SSH

`ssh/` holds only `config.d/tailnet.conf` — MagicDNS aliases (`arch`, `laptop`, `pi`,
`server-ts`). The repo is public, so public IPs stay in each machine's untracked
`~/.ssh/config`, which must start with `Include config.d/*.conf`. `sleep-pc` powers off
through Hyprland (`hl.dsp.exec_cmd`) because polkit refuses `systemctl poweroff` from an
SSH session.

## GoPro pipeline

`gopro/` is the GoPro → Jellyfin workflow: 4K originals to MyCloud, a 1440p stream
copy to the VPS for Jellyfin, and `share.elyesghazel.ch` links. Full docs in
`gopro/README.md`; the VPS runbooks are `gopro/jellyfin-server-setup.md` and
`gopro/gopro-share-server.md`. Two things that aren't obvious from the code:

- **Encode profiles are stamped into each output's mp4 `comment` tag** (e.g.
  `gopro-enc:v2:1440p:h264:cq22`), and the skip-check compares that tag rather than
  testing file existence. Changing `RES`/`CODEC`/`CQ`/`ENC_VERSION` in
  `~/.config/gopro.conf` makes existing copies stale; `gopro backfill` redoes exactly
  those. Never "fix" the skip-check back to a plain `-s "$out"` test.
- **`gopro/server/` is deliberately not stowed** — it's the VPS side (nginx conf,
  dashboard builder), rsync'd to `/opt/docker/gopro-share/` on every `gopro share`
  run so the deployed copy can't drift from the repo.

## zunder plugins on Windows

zunder on the Windows work laptop runs the same plugins through WSL: `windows/zunder/zunder-wsl`
(symlinked to `~/.local/bin` in WSL) runs a plugin and rewrites its `run`/`term` actions, and
`zunder-wsl --sync` writes one `.cmd` wrapper per executable plugin into `%APPDATA%\zunder\plugins`.
Run it after adding a plugin. Plugins that touch the clipboard or Tailscale must detect WSL
(`microsoft` in `uname -r`; SSH sessions lack `WSL_DISTRO_NAME`) and use the Windows side (`powershell.exe`, `tailscale.exe`) - see `send`,
which Taildrops the clipboard (`SUPER+CTRL+S` on Arch snips straight to the last device).

## Unattended upgrades

`autoupdate/` runs `pacman -Syu` then `yay -Sua` daily as root, on AC power only. Sleep is
inhibited for the whole run, shutdown only while pacman writes packages: every pacman call,
yay's included (`--pacman`), goes through `autoupdate-pacman`, so poweroff still works during
hours of AUR compiling. `sudo autoupdate/setup.sh` installs it; re-run it after editing
any file there — the units and script are **copied** into `/etc` and `/usr/local/bin`,
never stowed, because root must not execute symlinks into a user-writable home. AUR builds
run as a dedicated passwordless `aurbuilder` system user whose only sudo right is
`/usr/bin/pacman`, so the user's own sudo keeps its password. The `IGNORE` array at the
top of `autoupdate` holds packages never built unattended (webkit2gtk — a ~1h from-source
rebuild); they stay at their installed version until rebuilt by hand. Failures (file conflicts,
Arch news manual interventions) fail the unit, and `OnFailure=` pushes the log tail to ntfy
(same URL/topic/token as `clip`). `setup.sh` copies those from `~/.claude/secrets.fish` into
root-only `/etc/autoupdate/ntfy.env`, so re-run it after rotating the token.

## CloudReve mount

`systemd/.config/systemd/user/rclone-cloudreve.service` mounts the `CloudReve:` rclone
remote at `/mnt/cloudreve`. Its `--contimeout`/`--timeout`/`--low-level-retries` flags are
load-bearing: with `--vfs-cache-mode full`, `open()` blocks until the file is downloaded, so
a server that stalls on GET used to leave apps (BambuStudio's recent-files list) stuck in
unkillable `D` state. Don't drop them. The remote itself lives in the untracked
`~/.config/rclone/rclone.conf`.

## Setup guide

`docs/setup.md` is the public, from-scratch install guide. Keep it in sync when
`install.sh`, the stow package list, or a secret's location changes, and never put real
values in it — placeholders only.

## Multi-machine workflow

`dotsync` tags commits with the hostname (`uname -n`), enabling multiple machines to push to the same repo. Machine-specific Hyprland settings belong in `conf/host.lua` only — shared modules should stay generic.
