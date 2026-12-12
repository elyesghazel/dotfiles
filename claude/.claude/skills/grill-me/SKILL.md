---
name: grill-me
description: Stress-test a plan or design by interviewing the user one question at a time, recommending an answer each time and resolving every branch of the decision tree; explores the codebase to self-answer. Use for "grill me", "poke holes in this plan", or design stress-tests before a big build.
---

Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one by one. For each question, give your recommended answer.

Ask the questions one at a time (use AskUserQuestion when the options are discrete, plain text otherwise).

If a question can be answered by exploring the codebase, explore the codebase instead of asking.

## Recording decisions

Do not write to `MEMORY.md` (that is the index of the shared memory, with a guarded header). When the grilling ends:

- Give a short summary of what was settled, what stayed open, and the risks found.
- Offer to save lasting decisions: project facts go into that project's `CLAUDE.md` or docs, personal preferences into `~/ai/memory` as a memory file. Only write after a yes.

## Docs mode (optional)

When a project keeps a glossary (`CONTEXT.md`) or architecture decision records (ADRs), anchor your questions to those terms instead of inventing language. Call out any answer that conflicts with an existing definition. As decisions settle, offer to write them back into the relevant doc.
