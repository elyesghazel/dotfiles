# Skill sources

Provenance for the skills in this directory. Three were installed from public repos by a
skill installer that tracked them in `~/.agents/.skill-lock.json`; that directory has been
removed in favour of this repo, so the upstream references are recorded here instead. To
update a vendored skill, re-fetch the path below and diff it in.

## Vendored from upstream

| Skill | Upstream | Path in upstream | Vendored |
|---|---|---|---|
| `content-strategy` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/content-strategy/` | 2026-06-11 |
| `mega-goal-prompt` | [agentara/skills](https://github.com/agentara/skills) | `skills/productivity/mega-goal-prompt/` | 2026-06-11 |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills) | `skills/find-skills/` | 2026-06-11 |
| `mmmmealplan` | [philippdubach/mmmmealplan](https://github.com/philippdubach/mmmmealplan) | repo root (minus `install.sh`) | 2026-10-14 |
| `unslop` | [heydamir/unslop](https://github.com/heydamir/unslop) | `skills/unslop/` (minus `agents/openai.yaml`) | 2026-11-23 |
| `last30days` | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | `skills/last30days/` (hardened, gitignored, see below) | 2026-12-01 |
| `remotion-video`, `motion-art-direction`, `animation-principles`, `explainer-video`, `repo-launch-video`, `chart-animation`, `animated-infographic`, `javascript-animation` | [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills) (MIT) | `skills/<name>/` (dropped `talking-head-b-roll`, `lower-thirds`) | 2026-12-09 |
| `threejs-animation`, `threejs-asset-pipeline`, `threejs-fundamentals`, `threejs-geometry`, `threejs-interaction`, `threejs-lighting`, `threejs-loaders`, `threejs-materials`, `threejs-performance`, `threejs-postprocessing`, `threejs-react-three-fiber`, `threejs-shaders`, `threejs-textures` | [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) (MIT, three.js r186) | `skills/<name>/` | 2026-12-09 |
| `decruft`, `grill-me` | [isaaclins/.config](https://github.com/isaaclins/.config) (Unlicense) | `agents/skills/<name>/` | 2026-12-12 |
| `improve` | [shadcn](https://github.com/shadcn) skill, MIT, via [isaaclins/.config](https://github.com/isaaclins/.config) | `agents/skills/improve/` | 2026-12-12 |

Upstream folder hashes at vendor time:

```
content-strategy  8a2387b41d046b1b5a72a346103120b3c28e8bf5
mega-goal-prompt  88cbe8433a97a1c3e0e8225ed9dc0532bc3926e5
find-skills       3013fdeb8a11b10b1eb795ec3ae8bfca38f7c26d
mmmmealplan       64ae9a6a4d650e14971de3ff7277c77c5c9a3efc  (commit)
unslop            620163eedb3529d9cd23a3994ed8d287d06f760d  (commit)
```

## last30days (hardened, not tracked)

Commit `28fc8d4f40f8a9b53278e562075b78fe333ee417` (v4.8.1). Re-apply on every update, after reviewing the diff:

- dropped `assets/`, `agents/` and in `scripts/`: box_chrome_login, capture_brief_hook, setup-keychain,
  setup-pass, build-skill, compare, test-v1-vs-v2, test_device_auth, evaluate_search_quality, verify_v3,
  x_lane_parity, reddit_canary, watchlist, briefing
- `scripts/lib/rust_accel.py` `engine_mode()` returns `python` (no native binary download)
- `scripts/lib/github.py` no `gh auth token` fallback
- `SKILL.md` "Local install rules" block (no setup, hooks, publish, installers or cookies)
- `scripts/lib/env.py` `reddit_session_gate()` / `read_reddit_session_cookie()` read only
  `~/.config/last30days/reddit_session` (written by `~/.local/bin/last30days-reddit-sync` on the VPS,
  a separate account); no browser store is read
- config in `~/.config/last30days/.env` (cookies off, local reasoning, `SETUP_COMPLETE=true`)

## Shared

`sdx-design` — authored here, documenting the public
[SDX design system](https://sdx.swisscom.com). A copy was shared with a colleague and lives
at [isaaclins/.config](https://github.com/isaaclins/.config/tree/main/agents/skills/sdx-design)
(`agents/skills/sdx-design/`). As of 2026-08-17 the two are identical apart from the
frontmatter `description`; this repo's version lists the concrete components, which gives the
model more to match on. **This repo is authoritative** — if the copies drift, reconcile here
first.

## Local

`drawio-skill`, `ui-ux-pro-max`, `graphify`, `markitdown`, `excalidraw-boards`, `video-cut`,
`apple-reminders`, `lidl` —
maintained in this repo. `excalidraw-boards` and `markitdown` depend on the MCP servers registered by
`../bin/mcp-bootstrap.fish`.

`video-cut` was written on 2026-08-20 while cutting the 24 July 2026 Appenzell footage, and
encodes what that edit actually cost to get right: transcribe before cutting, watch the
contact sheets, keep the music bed out of the render. Its `scripts/` are the generalised
versions of the ones in that project.

`apple-reminders` drives the `remind` and `icloud` fish functions, which need pyicloud
installed as a uv tool (`install.sh` does it) and a one-time interactive
`icloud auth login`.

`lidl` (written 2026-10-14) searches the lidl.ch storefront search API (`/q/api/search`), which
answers 401 unless the request carries browser `Sec-Fetch-*` headers. It indexes ~700 items:
offers plus a slice of the regular range, not the full in-store assortment. Cache lives in
`~/.cache/lidl-ch/`, outside this repo.

Commits vendored 2026-12-09: `iart-ai/motion-skills` `eaa73411fc299ef205c89ada88f0d74f018378d1`,
`CloudAI-X/threejs-skills` `0e181866f095b5f06d005133876e926515390d95`. Reviewed before install: no network calls
outside `talking-head-b-roll` (not installed); scripts only run ffmpeg/Playwright/remotion locally.
