---
name: researcher
description: Research a topic from real sources end-to-end and produce a fully-cited skill from the findings. Use whenever the user asks to "research X", "build a knowledge graph of X", "make a skill for X based on real sources", "learn X from official docs/articles/videos", "compile notes on X with citations", or anything that requires gathering external knowledge from the web with zero hallucination. Triggers on phrases involving research, knowledge graphs, study, deep-dive, learn from sources, cite, gather references, or building a knowledge base for an unfamiliar topic. Even if the user does not say "research", invoke this skill whenever the request requires external sources and a structured deliverable.
---

# Researcher

A skill that turns a research prompt into a fully-cited output skill, grounded only in real sources fetched from the web. The single non-negotiable rule is **no hallucination**: every claim in every artifact must trace back to an approved URL.

## When to use this skill

Trigger when the user asks to learn about a topic from external sources and produce a structured deliverable. Typical prompts:

- "Research and make a knowledge graph of Swift concurrency"
- "Build me a skill on X based on the official docs"
- "Compile cited notes on the React 19 compiler"
- "I want a deep-dive on protocol buffers from real articles, no fluff from your training data"

Do **not** trigger for purely conversational answers, opinion writing, or tasks that don't end in a cited artifact.

## The non-negotiable rule

Read [references/citation-rules.md](references/citation-rules.md) before writing anything. The summary:

> If the source does not say it, do not write it. Use [NEEDS-SOURCE] markers and gap reports — never fall back on training data.

Every agent prompt and every output file enforces this rule. Violating it defeats the entire purpose of the skill.

## Workspace

Each invocation gets a fresh workspace at `research-workspace/<topic-slug>/` (relative to the working directory). Read [references/workspace-layout.md](references/workspace-layout.md) for the directory contract — what file exists at each phase and which agent reads/writes it.

## Workflow (7 phases)

### Phase 0 — Setup

1. Confirm the topic with the user in one sentence if their prompt is ambiguous, otherwise proceed.
2. Derive a kebab-case slug from the topic (e.g. `swift-concurrency-graph`).
3. Run the workspace scaffolder:

   ```bash
   python .claude/skills/researcher/scripts/init_workspace.py <slug>
   ```

   This creates `research-workspace/<slug>/` with templates copied in.
4. Write the verbatim user prompt into `research-workspace/<slug>/topic.md`.

### Phase 1 — Source discovery (parallel)

Spawn **up to 4 `source-gatherer` agents in a single message**, each focused on one source class:

1. **Official documentation** — vendor specs, language docs, RFC/W3C/etc.
2. **Conference talks and videos** — WWDC, YouTube, Vimeo (note transcript availability).
3. **Articles and blog posts** — vendor engineering blogs, Medium, Substack, github.io.
4. **Books, papers, repos** — ArXiv, O'Reilly TOC pages, GitHub READMEs.

Each agent receives the topic and its source class, returns candidate entries with `{id, url, title, type, author, published_date, why_relevant, requires_auth}`. Read [agents/source-gatherer.md](agents/source-gatherer.md) for the full prompt. Search strategies per class are in [references/source-discovery.md](references/source-discovery.md).

When all four return:
- Merge results into `research-workspace/<slug>/sources.json`, deduped by URL, with stable ids `src-NNN`.
- Render `research-workspace/<slug>/sources-approved.md` from `assets/sources-checklist-template.md`, with one section per source class and one `[ ]` checkbox per source.

### Phase 2 — Approval

1. Tell the user: "Open `research-workspace/<slug>/sources-approved.md`. Tick boxes to keep, leave unchecked to drop, and append new URLs under `## Manual additions`. Reply 'continue' when done."
2. **Wait** for the user. Do not proceed until they signal continue.
3. Run:

   ```bash
   python .claude/skills/researcher/scripts/parse_approval.py <slug>
   ```

   This produces `research-workspace/<slug>/sources-final.json`. Report the count of approved sources.

### Phase 3 — Note extraction (parallel batches)

For each source in `sources-final.json`, spawn a `note-taker` agent. Run them in **batches of 3–5 in parallel** to stay within tool limits. Each agent:

- `WebFetch`es the URL.
- Writes `research-workspace/<slug>/notes/<source-id>.md` per the rubric in [references/note-taking-rubric.md](references/note-taking-rubric.md).
- If the page is gated, paywalled, login-required, or `WebFetch` returns nothing useful, writes the file with frontmatter `status: needs-paste` and stops.

After all batches: scan `notes/` for any `status: needs-paste` files. If any exist:

1. List them to the user with their URLs.
2. Ask the user to paste the content (or transcript) directly into the notes file under a `## Pasted content` section.
3. Wait for "continue", then re-run note-taking on **only those files** (read the pasted section instead of fetching).

The full agent prompt is in [agents/note-taker.md](agents/note-taker.md).

### Phase 4 — Gap detection

Spawn the `synthesizer` agent in **gap-detect mode** (input: `mode: gap-detect`). It:

- Reads `topic.md` and outlines subtopics implied by the prompt.
- Reads every notes file.
- Writes `research-workspace/<slug>/gaps.md` listing subtopics with no coverage, or writes "No gaps." if everything is covered.

If gaps exist:

1. Show `gaps.md` to the user.
2. Ask them to either (a) append URLs to `sources-approved.md` under `## Gap fills` and reply continue, or (b) accept the gaps as-is and reply continue.
3. If they added URLs: re-parse approval, re-run note-taking on only the new entries, then re-run gap-detect. Loop at most twice — after that, accept remaining gaps and proceed.

The agent prompt is in [agents/synthesizer.md](agents/synthesizer.md).

### Phase 5 — Synthesis

Spawn the same `synthesizer` agent in **synthesize mode** (input: `mode: synthesize`). It:

- Reads `topic.md` and every notes file.
- Writes `research-workspace/<slug>/synthesis.md` per the structure in [references/synthesis-format.md](references/synthesis-format.md).
- Every claim ends with a `(SRC: <id> §<section>)` marker.
- Uncovered subsections are marked `[NEEDS-SOURCE]` — never filled from training data.

### Phase 6 — Skill authoring

Spawn the `skill-author` agent. The output skill lands directly at `.claude/skills/<slug>/` (project-level, immediately discoverable as `/<slug>`); the workspace at `research-workspace/<slug>/` keeps only build artifacts (notes, synthesis, sources-final.json) for audit purposes.

The agent:

- Reads `synthesis.md`, `sources-final.json`, and `topic.md` from the workspace.
- Writes `.claude/skills/<slug>/references/*.md` first — the **primary content store** — transcribing each synthesis section with `(SRC: ...)` markers stripped. Standard mapping: `key-concepts.md`, `patterns.md`, `pitfalls.md`, `examples.md`. Verbatim blockquotes are preserved.
- Writes a slim `.claude/skills/<slug>/SKILL.md` (frontmatter, `## When to use`, `## Quick orientation`, `## Reference material`). **No citations. No links to `sources.md`.** Target <200 lines.
- Runs `python .claude/skills/researcher/scripts/populate_sources.py <slug>` to generate `.claude/skills/<slug>/sources.md` as a flat **audit ledger** — never linked from the operational chain.
- Optionally adds `.claude/skills/<slug>/agents/*.md` only when the synthesis describes a multi-step workflow worth delegating.

The agent prompt and translation rules are in [agents/skill-author.md](agents/skill-author.md) and [references/skill-authoring.md](references/skill-authoring.md).

### Phase 7 — Validation

Run:

```bash
python .claude/skills/researcher/scripts/validate_citations.py <slug>
```

This validates the full chain:

- **Upstream provenance**: every `(SRC: <id> ...)` in `research-workspace/<slug>/notes/*.md` and `synthesis.md` resolves to an entry in `sources-final.json`. Synthesis claim-shaped sentences without citations are flagged.
- **Output skill is citation-stripped**: warns if any `(SRC: ...)`, `[^src-N]`, or link to `sources.md` appears in `.claude/skills/<slug>/SKILL.md` or `references/*.md` (the skill-author should have stripped them).
- **Audit ledger completeness**: `.claude/skills/<slug>/sources.md` mentions every id from `sources-final.json`.

Exits non-zero on errors. Warnings surface for human review.

If validation fails, send the report to the `skill-author` agent (or the `synthesizer` if upstream errors) for a revision pass and re-run. After it passes:

1. Show the user the final tree (`ls -R .claude/skills/<slug>`).
2. Tell the user: "The skill is live at `.claude/skills/<slug>/` and is discoverable as `/<slug>` from this project. The audit trail (notes, synthesis, sources-final.json) is preserved at `research-workspace/<slug>/` for verification."

The skill is installed the moment authoring finishes — there is no separate copy step.

## Parallelism rules

- Phase 1 spawns up to **4 source-gatherers in one message** (single tool-use block with multiple Agent calls).
- Phase 3 spawns **3–5 note-takers per batch** in one message; iterate batches sequentially.
- Phases 4, 5, 6 spawn **one agent each** (sequential, since each depends on the previous).
- Never spawn more than 5 agents in a single message — tool limits and rate limits.

## Resuming a partial run

The workspace is the source of truth. If the user comes back later, read [references/workspace-layout.md](references/workspace-layout.md) to figure out which phase completed last (by which files exist) and resume from there.

## Anti-hallucination defense in depth

1. Source-grounded notes — every bullet has a `(SRC: ...)` anchor.
2. Verbatim definitions — canonical terms captured as direct quotes.
3. Synthesizer is told it has no knowledge outside `notes/`.
4. `validate_citations.py` runs before the skill is declared done.
5. Gaps surface to the user — never papered over.
6. All agent prompts carry the same hard line: "If the source does not say it, do not write it."
7. Every source records access date — version-sensitive claims pin to a date.

Read [references/citation-rules.md](references/citation-rules.md) for worked examples of acceptable vs. forbidden synthesis.
