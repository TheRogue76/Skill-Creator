# Workspace layout — directory contract

Each invocation of the `researcher` skill creates a workspace at:

```
research-workspace/<topic-slug>/
```

This document is the single source of truth for what files exist, when they're written, and which agent reads them. It also doubles as the "where am I in the workflow?" lookup when resuming a partial run.

## Full directory tree

```
research-workspace/<slug>/
├── topic.md                      # Phase 0: verbatim user prompt
├── sources.json                  # Phase 1: all discovered candidates
├── sources-approved.md           # Phase 1→2: markdown checklist (user edits)
├── sources-final.json            # Phase 2: parsed approved set
├── notes/                        # Phase 3: one file per approved source
│   └── <source-id>.md
├── gaps.md                       # Phase 4: uncovered subtopics (or "No gaps.")
├── synthesis.md                  # Phase 5: combined knowledge artifact
└── output-skill/                 # Phase 6: the new skill produced
    ├── SKILL.md
    ├── sources.md
    ├── references/               # optional, chunked deep-dives
    └── agents/                   # optional, only when delegation is needed
```

## Phase-by-phase contract

### Phase 0 — Setup

| File | Written by | Purpose |
|---|---|---|
| `topic.md` | orchestrator | Verbatim user prompt + a single-line "topic:" header. |

`topic.md` template:

```markdown
---
topic: <one-line topic from the user>
slug: <kebab-case slug>
created: YYYY-MM-DD
---

# Original prompt

<verbatim user prompt>
```

### Phase 1 — Source discovery

| File | Written by | Purpose |
|---|---|---|
| `sources.json` | orchestrator (merged from gatherers) | All deduped candidate sources. |
| `sources-approved.md` | orchestrator (rendered from template) | Markdown checklist for the user. |

`sources.json` shape:

```json
{
  "topic_slug": "<slug>",
  "generated_at": "YYYY-MM-DDTHH:MM:SSZ",
  "sources": [
    {
      "id": "src-1",
      "url": "https://...",
      "title": "...",
      "type": "official-docs | video | article | book | paper | repo",
      "author": "... or null",
      "published_date": "YYYY-MM-DD or null",
      "why_relevant": "1-sentence excerpt from the search snippet",
      "requires_auth": false,
      "transcript_url": "... or null"
    }
  ]
}
```

### Phase 2 — Approval

| File | Written by | Purpose |
|---|---|---|
| `sources-approved.md` | user (edits in place) | Ticks `[x]` to keep, leaves `[ ]` to drop, appends `## Manual additions`. |
| `sources-final.json` | `parse_approval.py` | The approved subset, ids preserved, manual additions assigned new ids. |

`sources-final.json` has the same shape as `sources.json` minus dropped entries plus user additions.

### Phase 3 — Note extraction

| File | Written by | Purpose |
|---|---|---|
| `notes/<source-id>.md` | `note-taker` agent | Structured notes per [note-taking-rubric.md](note-taking-rubric.md). |

A notes file has frontmatter `status: complete` or `status: needs-paste`. Files with `needs-paste` are surfaced to the user for manual paste, then re-processed.

### Phase 4 — Gap detection

| File | Written by | Purpose |
|---|---|---|
| `gaps.md` | `synthesizer` (gap-detect mode) | List of uncovered subtopics, or "No gaps." |

`gaps.md` shape:

```markdown
# Coverage gaps

The following subtopics are implied by the prompt but not covered by any
notes file with `status: complete`:

## TaskGroup cancellation

- Likely sources: Swift Evolution proposal, Swift book chapter on
  structured concurrency, WWDC talk on Tasks.

## ...
```

If no gaps:

```markdown
# Coverage gaps

No gaps. Every implied subtopic is covered by at least one notes file.
```

### Phase 5 — Synthesis

| File | Written by | Purpose |
|---|---|---|
| `synthesis.md` | `synthesizer` (synthesize mode) | Combined knowledge artifact per [synthesis-format.md](synthesis-format.md). |

### Phase 6 — Skill authoring

| File | Written by | Purpose |
|---|---|---|
| `output-skill/SKILL.md` | `skill-author` agent | The new skill's main file. |
| `output-skill/sources.md` | `skill-author` | Full citation list. |
| `output-skill/references/*.md` | `skill-author` | Optional deep-dives when SKILL.md overflows. |
| `output-skill/agents/*.md` | `skill-author` | Optional sub-agents when delegation is genuinely needed. |

### Phase 7 — Validation

No new files are written by validation. `scripts/validate_citations.py` reads `output-skill/` and `sources-final.json`, prints a report to stdout, exits non-zero on failure.

## Resuming a partial run

To figure out which phase completed last, check which files exist in this order:

1. If `output-skill/SKILL.md` exists → Phase 6 done; continue at Phase 7.
2. Else if `synthesis.md` exists → Phase 5 done; continue at Phase 6.
3. Else if `gaps.md` exists → Phase 4 done; continue at Phase 5 (or loop back to Phase 3 if user added gap-fill URLs).
4. Else if any `notes/*.md` exist → Phase 3 in progress; resume by checking for `status: needs-paste` files first.
5. Else if `sources-final.json` exists → Phase 2 done; continue at Phase 3.
6. Else if `sources-approved.md` exists → Phase 1 done; user is in Phase 2.
7. Else if `sources.json` exists → Phase 1 partial.
8. Else if `topic.md` exists → Phase 0 done.
9. Else → fresh run, start at Phase 0.

## Cleanup

The `research-workspace/` directory is **not** auto-cleaned. The user may want to:

- Iterate on the same topic with new sources.
- Reuse notes for a different output skill.
- Audit citations after the fact.

If they ask to clean up, delete only the specific `<slug>/` subdirectory, never the whole `research-workspace/` parent.
