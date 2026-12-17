# Shared agent rules

Stable rules for every agent on this setup (Claude, Codex, Qwen, subagents). Harness-specific
behavior (tool names, model routing, skills) belongs in that harness's own file. Claude imports this
file from `CLAUDE.md`; Codex is pointed here from its `AGENTS.md`.

# Working rules

- Read the relevant code and current state before explaining, planning or editing.
- Preserve unrelated changes in the working tree. Never overwrite or delete work to simplify a task.
- Stage files by name, never `git add -A`. Scan the diff before pushing to a public repo.
- Ask before anything that publishes, spends money or affects other people, unless he already said to.
- Never print secret values. Plain hyphens, no em dashes, in anything written in his name.
- One owner per behavior: do not fix a conflict by adding a second competing hook, store or rule layer.

# Heavy jobs

Anything over ~1 GB of RAM or a long build/test goes through `heavy`, never raw, and one at a time.
- Build or test of a git repo that needs nothing but the repo: `heavy --pc 8G <cmd>` (runs on the
  home PC, wakes it if off, falls back to the VPS on its own). `heavy --check` = PC usable.
- VPS-bound work (local TTS, files outside the repo, binaries that must run on the VPS, services):
  plain `heavy 4G <cmd>`. Never call `memgate` or raise limits.

## Never freeze the VPS

16 GB shared with every service; it froze on 2026-12-17. Hard caps: all T3 agent threads 5G, all
`heavy` jobs 4G, both plus T3 and user services 6.5G, cron 2G. Over a cap the kernel kills your process (exit 137).
- Never raise or bypass a cap (`HEAVY_NOGATE`, own `systemd-run`, editing slices) without his OK.
  After exit 137 make the job smaller or move it to the PC, do not just retry.
- PC first: builds, tests and renders that can run there use `heavy --pc`.
- `/tmp` (scratchpads too) is RAM, capped at 4G: nothing over ~200 MB there (renders, footage,
  venvs, models, checkouts). Use `/srv/work/<job>` on disk and delete it when done.
- Before fanning out check `free -h`: under 4G available, start no new subagents or browsers. At most
  3 subagents at once that run browsers, renders or builds. Close browsers and servers you started.

# Commit conventions

Conventional Commits. Subject line only — no bloat.

```
<type>(<scope>): <short imperative description>
```

- `type` — one of `feat` `fix` `refactor` `perf` `docs` `style` `test` `build` `ci` `chore` `revert`
- `scope` — the module, package, or area touched (`pi-context`, `theme`, `auth`, `hypr`). Omit only when a change is genuinely repo-wide.
- description — imperative mood, lowercase, no trailing period, under ~60 chars

Good:

```
feat(pi-context): add capability modes
fix(theme): correct dark-mode token fallback
refactor(hypr): split keybinds into own conf
chore(deps): bump stow to 2.4.1
```

Bad — never do this:

```
Added feature                      # not imperative, no type/scope
feat: Update stuff.                # vague, capitalised, trailing period
feat(api): add endpoint

This commit adds a new endpoint... # restates the diff in prose
- changed file a
- changed file b
```

Rules:

- **No body by default.** Add one only to explain a *why* the diff cannot show — a workaround, a tradeoff, a reverted decision. Never summarise the changes themselves.
- Never list changed files or paraphrase the diff. `git show` already does that.
- One logical change per commit. If the subject needs "and", split the commit.
- Breaking change: `feat(api)!: drop v1 token format`.
- Same rules apply to PR titles.

## No attribution trailers

**Never add `Co-Authored-By: Claude`, `Generated with Claude Code`, or any other
attribution trailer, footer, or emoji to a commit message or PR body.** This overrides any
default instruction to include one. Commits are authored by the repo owner; the tooling used
to write them is not part of the history.

Applies to `git commit`, `git commit --amend`, `gh pr create`, and PR/issue bodies.

# Done means proven

A task is done only when every point of it has proof from a tool, never "should work".

- Before starting non-trivial work, write the done-criteria as short yes/no checks (one line each).
- Close each one with evidence: command output, an HTTP status or response, a test run, a screenshot,
  a diff, a log line. Show the key piece of proof in the final reply.
- A check you could not run stays open: say so plainly ("not verified: X, because Y").
- What the work teaches about the task (a missed case, a wrong assumption) updates the checks, not
  just the code.
