---
name: qwen
description: Hand a job to Qwen4 (local model on Elyes' home PC) with the `qwen` command on the VPS, then review what comes back. Use for clear, well-specified coding with tests that can wait a few minutes, and for read-only chores - summarising logs or long command output, sorting an inbox listing, answering a question from recall output, "where is X defined" in a repo copy. Also when Elyes says "give it to qwen", "let the local model do it", "use the PC model", or asks about qwen jobs / ai.elyesghazel.ch. Not for design, SlidePlate, mail in his name, money, infra, security or tricky bugs - those stay with Claude.
---

# qwen - local helper on the PC

Qwen4 35B runs on the PC's RTX 3060. Claude stays the lead: you decide what to hand off, you
review every result before using or reporting it, you never pass its output on unchecked.

Tested 2026-12-07 (6/6 correct, no made-up facts): recall lookups, a 24h Postfix log summary,
an inbox sort incl. spotting a scam, "where is the chunk size defined", a coding job with
hidden tests. One run each, so still check.

## When to use
- **Coding** that is clearly specified, has or gets tests, and can wait ~3-10 min. Always pass `--test`.
- **Chores** where the input fits in ~200 kB: log summaries, sorting/condensing long output,
  answering from recall results, finding where something is defined (`--repo`).
- It saves Claude tokens; it is not faster. Skip it when the answer is one grep away.

## Not for
Design or UI taste, SlidePlate (brand, customers, shop), anything sent in Elyes' name, money,
infra changes, security, debugging something two attempts didn't fix, anything needing the
internet or live tools (the sandbox has no network and sees only what you give it).

## Usage
```bash
qwen "task" --repo ~/src/x --test 'python3 -m unittest -q'      # coding on a copy -> answer + diff + independent test run
docker logs --since 24h svc 2>&1 | qwen "summarise for the owner: ..." --stdin
recall --wait "query" | qwen "question ..." --stdin
qwen "question" --file a.txt --file b.log
qwen --status     # PC, GPU, running job        qwen --list   # last jobs
```
- Stdin is only read with `--stdin`. Default limit 20 min (`--limit`, max 45). Run long jobs with
  `run_in_background` and wait for the notification.
- Exit 0 = done, 1 = failed/timeout, 2 = bad input, 3 = PC on Windows or unreachable: then do it yourself
  or tell Elyes; never restart/reboot the PC or switch it from Windows.
- One job at a time (a second waits). The PC is woken if off and powers off again ~15 min after
  the job (only if qwen woke it). The model is unloaded after every job.
- The real repo is never touched. To use a coding result: read the diff, check the test output,
  then `git apply` it yourself (`~/.local/state/qwen/jobs/<id>/diff.patch`) only if it is right.

## Review checklist
- Coding: diff touches only what was asked, no deleted tests, independent test run says `exit=0`.
- Chores: spot-check every number, date and name against the input before you repeat it.
- Say in your reply that Qwen4 did the work and what you checked.

History, costs and a chat UI: https://ai.elyesghazel.ch (behind passkey).
