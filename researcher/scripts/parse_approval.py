#!/usr/bin/env python3
"""Parse a user-edited sources-approved.md back into sources-final.json.

The approval markdown follows the template at
researcher/assets/sources-checklist-template.md. Each candidate source
appears as a checklist item:

    - [ ] **src-1** — <title>
      - URL: <url>
      - <metadata lines...>

A ticked box (`- [x]`) keeps the source. An unticked box drops it.

Manual additions live in a `## Manual additions` section at the bottom,
where the user pastes URLs (one per line, optionally with a title after a
` — ` separator). Manual additions get fresh ids continuing from the highest
existing id in sources.json.

The script reads:
    research-workspace/<slug>/sources.json
    research-workspace/<slug>/sources-approved.md

And writes:
    research-workspace/<slug>/sources-final.json

Usage:
    python parse_approval.py <slug>
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from pathlib import Path


CHECKBOX_RE = re.compile(
    r"^\s*-\s*\[(?P<state>[ xX])\]\s*\*\*(?P<id>src-\d+)\*\*\s*(?:[—-]\s*(?P<title>.*?))?\s*$"
)
URL_LINE_RE = re.compile(r"^\s*-\s*URL:\s*(?P<url>\S+)\s*$", re.IGNORECASE)
MANUAL_ADDITIONS_HEADING_RE = re.compile(
    r"^\s*##\s+Manual additions\s*$", re.IGNORECASE
)
GAP_FILLS_HEADING_RE = re.compile(
    r"^\s*##\s+Gap fills\s*$", re.IGNORECASE
)
URL_BARE_RE = re.compile(r"https?://\S+")


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_approval(approved_md: str, sources_index: dict[str, dict]) -> tuple[
    list[dict], list[dict], list[dict]
]:
    """Return (approved_existing, manual_additions, gap_fills).

    approved_existing: entries from sources.json whose box is ticked.
    manual_additions: entries the user appended under '## Manual additions'.
    gap_fills:        entries the user appended under '## Gap fills'.
    """
    approved_existing: list[dict] = []
    manual_additions: list[dict] = []
    gap_fills: list[dict] = []

    section: str = "candidates"  # candidates | manual | gap-fills

    for raw in approved_md.splitlines():
        line = raw.rstrip()

        if MANUAL_ADDITIONS_HEADING_RE.match(line):
            section = "manual"
            continue
        if GAP_FILLS_HEADING_RE.match(line):
            section = "gap-fills"
            continue
        # Any other H2 resets to candidates section
        if line.startswith("## ") and section != "candidates":
            section = "candidates"

        if section == "candidates":
            m = CHECKBOX_RE.match(line)
            if m and m.group("state").lower() == "x":
                src_id = m.group("id")
                if src_id in sources_index:
                    approved_existing.append(sources_index[src_id])
                else:
                    print(
                        f"WARN: ticked id {src_id} not in sources.json — skipped",
                        file=sys.stderr,
                    )
        else:
            # Manual / gap-fill section: harvest URLs from any lines
            for url_match in URL_BARE_RE.finditer(line):
                url = url_match.group(0).rstrip(".,;)")
                # Try to grab a title after a ' — ' separator
                title = None
                if " — " in line:
                    after = line.split(" — ", 1)[1].strip()
                    # Strip leading dashes/asterisks
                    title = after.lstrip("- *").strip() or None
                entry = {
                    "id": "<assigned>",
                    "url": url,
                    "title": title,
                    "type": "article",  # default; user can edit later
                    "author": None,
                    "published_date": None,
                    "why_relevant": "manual addition by user",
                    "requires_auth": False,
                    "transcript_url": None,
                    "manual_added": True,
                }
                if section == "manual":
                    manual_additions.append(entry)
                else:
                    gap_fills.append(entry)

    return approved_existing, manual_additions, gap_fills


def assign_ids(
    next_id: int,
    entries: list[dict],
) -> list[dict]:
    out = []
    for entry in entries:
        new = dict(entry)
        new["id"] = f"src-{next_id}"
        next_id += 1
        out.append(new)
    return out


def highest_id(sources: list[dict]) -> int:
    n = 0
    for s in sources:
        sid = s.get("id", "")
        m = re.match(r"src-(\d+)", sid)
        if m:
            n = max(n, int(m.group(1)))
    return n


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Parse sources-approved.md into sources-final.json."
    )
    parser.add_argument("slug", help="kebab-case topic slug")
    args = parser.parse_args(argv)

    workspace = Path.cwd() / "research-workspace" / args.slug
    sources_path = workspace / "sources.json"
    approved_path = workspace / "sources-approved.md"
    final_path = workspace / "sources-final.json"

    if not sources_path.exists():
        print(f"ERROR: {sources_path} not found", file=sys.stderr)
        return 2
    if not approved_path.exists():
        print(f"ERROR: {approved_path} not found", file=sys.stderr)
        return 2

    sources_doc = json.loads(sources_path.read_text(encoding="utf-8"))
    sources_list = sources_doc.get("sources", [])
    sources_index = {s["id"]: s for s in sources_list}

    approved_md = approved_path.read_text(encoding="utf-8")
    approved_existing, manual_additions, gap_fills = parse_approval(
        approved_md, sources_index
    )

    next_id = highest_id(sources_list) + 1
    manual_with_ids = assign_ids(next_id, manual_additions)
    next_id += len(manual_with_ids)
    gap_fills_with_ids = assign_ids(next_id, gap_fills)
    next_id += len(gap_fills_with_ids)

    final_sources = approved_existing + manual_with_ids + gap_fills_with_ids

    final_doc = {
        "topic_slug": sources_doc.get("topic_slug", args.slug),
        "generated_at": now_iso(),
        "sources": final_sources,
    }

    final_path.write_text(json.dumps(final_doc, indent=2) + "\n", encoding="utf-8")

    print(
        f"Wrote {final_path.relative_to(Path.cwd())}\n"
        f"  approved from candidates: {len(approved_existing)}\n"
        f"  manual additions:         {len(manual_with_ids)}\n"
        f"  gap fills:                {len(gap_fills_with_ids)}\n"
        f"  total approved:           {len(final_sources)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
