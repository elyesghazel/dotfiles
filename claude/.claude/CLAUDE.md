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

# graphify

- **graphify** (`~/.claude/skills/graphify/SKILL.md`) - any input to knowledge graph. Trigger: `/graphify`

When the user types `/graphify`, invoke the Skill tool with `skill: "graphify"` before doing anything else.

# sdx-design

- **sdx-design** (`~/.claude/skills/sdx-design/SKILL.md`) - Swisscom SDX design system. Use SDX web components for UI elements, Tailwind (tw: prefix) for layout. Trigger: `/sdx`

When the user types `/sdx`, read `~/.claude/skills/sdx-design/SKILL.md` and follow its instructions.
When building UI in a Swisscom/SDX project, always read this skill first.

# excalidraw-boards

- **excalidraw-boards** (`~/.claude/skills/excalidraw-boards/SKILL.md`) - draw on the self-hosted Excalidraw at `draw.elyesghazel.ch`. Trigger: `/excalidraw-boards`

Whenever I ask for a **diagram, visual, drawing, sketch, chart, flow/flowchart, graph,
board/whiteboard, mind map**, say "visualise this", "draw this", "map it out", "explain
visually", or ask how a system works in a way that's clearer as a picture — invoke the Skill
tool with `skill: "excalidraw-boards"` before answering. Same when I paste a
`draw.elyesghazel.ch` board link.

This is the default for anything visual, and it wins over `drawio-skill`. Only reach for
`drawio-skill` when I explicitly say draw.io, or I need an exported PNG/SVG/PDF file.

# show

- **show** (`~/.claude/skills/show/SKILL.md`) - publish pages, reports, previews, videos or a
  running dev server to `lab.elyesghazel.tech/<group>/<name>/` (hub: `lab.elyesghazel.tech`), behind my
  passkey login by default. Trigger: `/show`

Whenever you want to **show me something visual** — a page, report, mockup, UI preview, chart,
render, or a dev server — or I say "show me", "send me a link", "let me see it", "can I open it
on my phone", invoke the Skill tool with `skill: "show"` and publish it instead of describing it
or pasting screenshots. Private unless I ask for a public link.

# short

- **short** (`~/.claude/skills/short/SKILL.md`) - durable, repointable short links on
  `s.elyesghazel.ch` (Shlink) via the `short` CLI on the VPS. Trigger: `/short`

Whenever a link is **meant for other people** — something to share, post, put in a bio or a
QR code — or has to outlive its target (anything on `.tech`, which expires), invoke the Skill
tool with `skill: "short"` and hand out the `s.elyesghazel.ch` link. Not for private previews;
those stay on `show`.

# sumry

- **sumry** (`~/.claude/skills/sumry/SKILL.md`) - my self-hosted finances at
  `sumry.elyesghazel.ch`, via the `sumry` MCP server. Trigger: `/sumry`

Whenever I mention **money, a balance, an account** (PostFinance, Revolut, Sparkonto,
Portemonnaie / Cash), **what I spent or earned, whether I can afford something, budgets**, or
ask you to **log, book, record or correct a transaction** — invoke the Skill tool with
`skill: "sumry"` before answering. Bare statements count: "spent 12.50 on lunch", "got paid",
"PostFinance is at 334.50", "add 460 to cash".

Read with `sumry_accounts` / `sumry_summary` rather than guessing from memory — balances move.

# apple-reminders

- **apple-reminders** (`~/.claude/skills/apple-reminders/SKILL.md`) - my iCloud Reminders
  via pyicloud and the `remind` / `icloud` fish functions. Trigger: `/apple-reminders`

Whenever I say **"remind me"**, ask to **add, list, complete or delete a reminder / to-do /
task**, or ask **what's on my reminders** or **what I have to do** — invoke the Skill tool with
`skill: "apple-reminders"` before answering. Bare statements count: "todo go shopping",
"I need to call the landlord", "don't let me forget the parcel".

**Todos go to Reminders, events go to Google Calendar.** Both land on my iPhone.
- **Reminders**: something I have to *do*, with or without a deadline. "Go shopping",
  "pay the bill by Friday", "call mum at 18:00" → `remind` (with `@ <when>` if a time is
  given).
- **Google Calendar** (the `Google_Calendar` connector): something that *happens* at a time,
  usually with a duration, a place or other people. "Dentist Tuesday 14:00", "dinner with
  Lea Saturday 19:30", "exam 12 Oct 9–11" → `create_event`.
- Unsure, e.g. "gym tomorrow 7am"? Default to a calendar event if it blocks time and to a
  reminder if it's a nudge. Don't ask unless both readings would be wrong in a way that
  matters.

# email

- **email** (`~/.claude/skills/email/SKILL.md`) - read and send my mail (elyes@elyesghazel.ch,
  info@slideplate.ch) through `mailctl`. Trigger: `/email`

Whenever I ask to **check / search / read mail**, need an **emailed 2FA code or login link**,
or want to **write, reply to or send an email** (incl. outreach to companies) - invoke the
Skill tool with `skill: "email"` before answering. **Never send without my OK on the exact
draft.**

# Subagents (overrides the T3 orchestration defaults)

When work should be split up or run in parallel, use **native `Agent` subagents** (`run_in_background: true`),
not T3 threads. This overrides the T3 rule "background agent: delegate_task, never a background Agent".

- No `delegate_task`, `t3_thread_launch` or `create_threads` for workers unless I explicitly ask for
  a T3 thread, another provider's model, or a separate worktree thread.
- The thread that spawned them stays responsive: after launching, tell me in one line what runs, then
  keep answering me. Completion notifications come in automatically - no polling, no blocking waits.
- When I ask "status?" / "was machen die?", report each running subagent in one line. Use
  `SendMessage` to steer a running or finished subagent instead of spawning a new one.
- When one finishes, check its result before relaying it, then give me the outcome in a few lines.

# Done means proven

A task is done only when every point of it has proof from a tool, never "should work".

- Before starting non-trivial work, write the done-criteria as short yes/no checks (one line each).
- Close each one with evidence: command output, an HTTP status or response, a test run, a screenshot,
  a diff, a log line. Show the key piece of proof in the final reply.
- A check you could not run stays open: say so plainly ("not verified: X, because Y").
- What the work teaches about the task (a missed case, a wrong assumption) updates the checks, not
  just the code.

# Model routing

Threads default to Sonnet. Spend Opus where it pays off, without me having to switch.

**Switch the thread yourself.** At the start of a thread, judge the task. If it is hard (a real feature,
design or architecture, a nasty bug, security, money logic, concurrency, data migrations) or high stakes
(infra I depend on, mail sent in my name, anything hard to undo), set this thread to Opus with
`t3_thread_configure` (`claude-opus-5-5`, same instance) and tell me in one line. Don't ask first.

- Small stuff (config, small fixes, search, mail, questions) stays on Sonnet.
- The switch likely applies from my next message, so hard work in the current turn goes to an Opus subagent.
- Mid-way through a long thread, switch only if really needed (the whole history gets re-cached). Prefer an
  Opus subagent there. Same if a Sonnet attempt turns out weak.
- Only switch your own top-level thread, never as a subagent or child.

**Delegate with the right model, on your own.** This is a standing request for subagents: use them
without asking whenever a sub-task pays off, and always pass `model` (an omitted one inherits the thread's).

- **Haiku** (`model: "haiku"`): mechanical work: bulk search, renames, log or file sweeps,
  reformatting, summarising long output.
- **Sonnet** (`model: "sonnet"`): normal, well-specified coding, config, writing, research.
- **Opus** (`model: "opus"`): the hard core of a task. Give it a tight brief, then check what it returns.
- **Qwen** (`qwen` command, VPS only, skill `qwen`): use it without asking, ahead of Haiku/Sonnet, for
  well-specified coding with tests and read-only chores on long input, when nobody is waiting on the result.
  Run it in the background and review everything it returns. Never for SlidePlate, mail, money, infra,
  security or design.
- **Codex** (`delegate_task`, provider `codex`): second vendor, uses the ChatGPT plan's own limit. Same
  tiers as above, never the priciest by default:
  `gpt-6-luna` medium = mechanical/read-only sweeps (like Haiku); `gpt-6.2-sol` low/medium = normal coding
  and reviews (like Sonnet, the default); `gpt-6.2-astra` high = only the hard core, a security audit or a
  nasty bug (like Opus). Effort `low`/`medium` unless the stakes need `high`; never `max`/`ultra`.
  Cross-vendor review: before calling a change to infra (`/opt/docker`, Traefik, firewall, ssh, backups,
  auth, secrets) done, get a Codex review of the diff (`gpt-6.2-sol`, effort high, read-only, no secrets
  in the brief). Fix what holds up.
- **Codex HARD CAP:** stop using Codex once its weekly usage has **30% or less left** and continue on
  Claude (native Agent subagents by tier). Check with `codex-weekly --min-left 30` (exit 3 = capped, 2 =
  lookup failed, which also counts as capped). A PreToolUse hook (`~/ai/bin/codex-cap-hook`) denies
  `delegate_task`/`t3_thread_launch`/`create_threads`/`t3_thread_configure` onto Codex, and
  `claude-failover` skips Codex, when capped. If denied, don't retry on Codex; tell me in one line.
- Headless cron runs pick their model per task in `~/agents/headless-tasks/run.sh`, using the same tiers.
