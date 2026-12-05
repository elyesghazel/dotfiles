# ELYES' DOTFILES

![Arch Linux](https://img.shields.io/badge/OS-Arch%20Linux-blue?style=for-the-badge&logo=arch-linux)
![WM](https://img.shields.io/badge/WM-Hyprland-89b4fa?style=for-the-badge&logo=hyprland)
![Shell](https://img.shields.io/badge/Shell-Fish-orange?style=for-the-badge&logo=fish)

![Screenshot](assets/image.png)

Personal configuration files for Arch Linux (Hyprland) and WSL (CLI).

---

## Structure

```
dotfiles/
├── RUNNING.md          inventory of services/timers/autostart on this machine
├── packages/
│   ├── pacman.txt      official Arch packages
│   ├── aur.txt         AUR packages
│   ├── exclude.txt     per-machine packages kept out of the lists (GPU drivers)
│   └── update.sh       export / list / diff packages, dump services
├── fish/               shell — functions, completions, conf.d
├── hypr/               Hyprland WM (Lua config, modular conf/)
├── waybar/             status bar
├── dunst/              notification daemon
├── kitty/              terminal emulator
├── starship/           shell prompt
├── vicinae/            launcher & clipboard
├── systemd/            user units (taildrop-inbox, rclone-cloudreve mount)
├── autoupdate/         daily unattended pacman + AUR upgrade (root timer, not stowed)
├── docs/               setup guide + how the non-obvious bits work (WoL, device transfer)
├── spicetify/          Spotify theming
├── claude/             Claude Code — global CLAUDE.md, settings, skills, MCP bootstrap
├── secrets/            `secrets` CLI + manifest - credential files synced from Vaultwarden
├── gopro/              GoPro → Jellyfin streaming pipeline (NVENC transcode + scripts)
└── zen/                `zen-folder`: pinned sidebar folders in Zen (server.json = Server folder)
```

See [`gopro/README.md`](gopro/README.md) for the full GoPro → Jellyfin workflow.

---

## Claude Code

`stow claude` links the whole global config into `~/.claude/`:

| Path | Sync | What |
|------|------|------|
| `CLAUDE.md` | symlink | Global instructions — commit conventions, skill triggers |
| `skills/` | symlink | 10 skills — see [below](#skills) |
| `bin/mcp-bootstrap.fish` | symlink | Recreates user-scope MCP servers |
| `settings.json` | **copy** | Model, effort, theme, statusline, plugins, marketplaces |

`settings.json` is deliberately **not** symlinked — Claude Code rewrites it atomically
(write temp + `rename`), which silently replaces a symlink with a regular file and severs it
from the repo. `claude/.stow-local-ignore` keeps stow off it; `install.sh` copies repo →
home, and `dotsync` copies home → repo before committing.

**MCP servers are not synced as a file.** They live in `~/.claude.json`, which also holds
OAuth tokens, `userID`, `machineID` and per-project history — so that file is gitignored.
The server *definitions* are tracked in `bin/mcp-bootstrap.fish` and the *secrets* are not:

```bash
secrets pull claude-mcp                                    # from Vaultwarden (docs/secrets.md), or:
cp ~/.claude/secrets.fish.example ~/.claude/secrets.fish   # gitignored
$EDITOR ~/.claude/secrets.fish                             # fill in real values
fish ~/.claude/bin/mcp-bootstrap.fish                      # idempotent
```

`install.sh` runs that last step automatically once `secrets.fish` exists.

Also never synced: `.credentials.json`, `settings.local.json` (machine-local permission
grants), and all session/history state. See [`claude/.gitignore`](claude/.gitignore).

> If a symlinked config ever turns back into a regular file, run `stow -R claude`.

### Skills

| Skill | What it does |
|---|---|
| `sdx-design` | Swisscom SDX design system — see below |
| `drawio-skill` | Diagrams as `.drawio` XML, exported via the draw.io desktop CLI |
| `ui-ux-pro-max` | UI/UX design intelligence — styles, palettes, font pairings, stacks |
| `graphify` | Turns code, docs, papers or video into a queryable knowledge graph |
| `excalidraw-boards` | Draws on the self-hosted Excalidraw at `draw.elyesghazel.ch` |
| `markitdown` | Converts PDF/Office/EPub/audio into Markdown |
| `content-strategy` | Content planning — topic clusters, editorial calendars |
| `mega-goal-prompt` | Interviews you, then emits a `/goal` prompt for autonomous runs |
| `find-skills` | Discovers and installs new skills |
| `video-cut` | Cuts raw camera footage into a finished film — see below |

`excalidraw-boards` and `markitdown` need their MCP servers registered first — see
`bin/mcp-bootstrap.fish` above. Upstream sources for the vendored skills are recorded in
[`claude/.claude/skills/SOURCES.md`](claude/.claude/skills/SOURCES.md).

#### sdx-design

Own work: a skill for the [SDX (Swisscom Digital Experience) design system](https://sdx.swisscom.com).
It makes Claude reach for SDX web components (`<sdx-*>`) for UI elements — buttons, inputs,
selects, dialogs, tabs, accordions, icons — and Tailwind with the `tw:` prefix for layout,
spacing and anything SDX does not cover. The rule it enforces is that the two never mix:
SDX components are never restyled with Tailwind colour or typography classes.

```
sdx-design/
├── SKILL.md                 setup, component/Tailwind split, layout patterns, rules
└── references/
    ├── components.md        full <sdx-*> API — props, events, slots
    ├── tokens.md            CSS custom properties — surfaces, borders, text, icons
    └── icons.md             icon names and usage
```

Triggered by `/sdx`, and loaded automatically when building UI in a Swisscom project.
SKILL.md is the entry point; the references are read on demand so the whole design system
does not sit in context.

A copy was shared with a colleague at
[isaaclins/.config](https://github.com/isaaclins/.config/tree/main/agents/skills/sdx-design).
That copy is a fork, not a link — **this repo is authoritative** and nothing syncs
automatically between the two.

#### video-cut

Own work: turning a folder of action-cam clips into an edited film. Written while cutting the
Appenzell footage, and shaped by what actually went wrong there.

```
video-cut/
├── SKILL.md                 order of work, the EDL, the traps
├── references/
│   ├── pipeline.md          scripts in detail, dissolve rules, render flags
│   └── audio.md             grade + audio profiles, ducking depths
└── scripts/
    ├── survey.py            specs table + contact sheets
    ├── transcribe.py        faster-whisper -> transcript.json
    ├── trim.py              edl.json -> cut, graded, levelled clips
    ├── timeline.py          -> frame-accurate timeline.json
    ├── speechmap.py         transcript -> film time, where music may breathe
    └── score.py             arranged, speech-ducked music bed + mux
```

The whole edit lives in one hand-written `edl.json`; everything else regenerates from it.
Three rules carry most of the value:

- **Transcribe before cutting.** Round timecodes chop people mid-sentence. Every in/out
  snaps to a transcript segment boundary.
- **Look at the footage.** Contact sheets, read as images, before any decision.
- **Keep music out of the render.** The picture takes tens of minutes; `score.py` muxes with
  `-c:v copy` in seconds, so the soundtrack can be re-tuned freely.

Needs `ffmpeg` and `numpy`; `transcribe.py` additionally needs `faster-whisper` in a venv.

---

## Commit conventions

[Conventional Commits](https://www.conventionalcommits.org/), subject line only:

```
feat(pi-context): add capability modes
fix(theme): correct dark-mode token fallback
chore(deps): bump stow to 2.4.1
```

No body unless it explains a *why* the diff cannot show. `dotsync "fix(waybar): ..."`
validates the format; bare `dotsync` falls back to `chore(sync): ...`. Full rules live in
[`claude/.claude/CLAUDE.md`](claude/.claude/CLAUDE.md), which Claude Code loads globally.

---

## Installation

**Full walkthrough: [`docs/setup.md`](docs/setup.md)**. It covers prerequisites, per-machine
config, secrets and accounts, WSL, and troubleshooting.

> **Note:** Review configs before running — some paths (monitor names, home dirs) are hardcoded for my machine.

```bash
git clone https://github.com/elyesghazel/dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh
```

This installs all packages from `packages/pacman.txt` and `packages/aur.txt`, links configs
via `stow`, and enables the user services and unattended upgrades. Secrets are never in the
repo; [section 6 of the guide](docs/setup.md#6-secrets-and-accounts) says where each one goes.

---

## Package Management

```bash
packages/update.sh update   # export installed packages → lists
packages/update.sh list     # show all packages in the lists
packages/update.sh diff     # compare system vs lists
```

Hardware drivers (the NVIDIA stack) are kept out of the shared lists by
[`packages/exclude.txt`](packages/exclude.txt) and installed per machine.

---

## Keybinds

| Keybind             | Action                      |
| ------------------- | --------------------------- |
| `SUPER + RETURN`    | Open Kitty terminal         |
| `SUPER + TAB`       | Hyprview (smartgrid)        |
| `ALT + SPACE`       | Vicinae launcher            |
| `SUPER + S`         | Screenshot → clipboard      |
| `SUPER + SHIFT + S` | Screenshot (area selection) |
| `SUPER + ALT + W`   | Randomize wallpaper         |
| `SUPER + B`         | Zen Browser                 |
| `SUPER + V`         | Clipboard history           |
| `SUPER + L`         | Lock screen                 |

---

## Fish Functions

| Command    | Description                                      |
| ---------- | ------------------------------------------------ |
| `dotsync`  | Update package lists and push everything to git  |
| `hconf`    | Quick-edit Hyprland config files                 |
| `npr`      | Create a new local project                       |
| `npu`      | Create a new GitHub repo                         |
| `update_all` | Update pacman + AUR + other tools              |
| `send`     | Taildrop files to a tailnet device — [docs](docs/device-transfer.md) |
| `clip`     | Push text to the phone via ntfy — [docs](docs/device-transfer.md) |
| `wake`     | Wake the desktop over WoL via the Pi — [docs](docs/wake-on-lan.md) |

---

## Theme

- **Font**: JetBrainsMono Nerd Font
- **Colors**: Catppuccin Mocha
- **Bar**: Waybar (pill style)
- **Notifications**: Dunst

---

_Maintained by Elyes_
