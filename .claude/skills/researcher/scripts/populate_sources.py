#!/usr/bin/env python3
"""Generate the deliverable skill's sources.md as a flat audit ledger.

Reads:
    research-workspace/<slug>/sources-final.json
    research-workspace/<slug>/notes/<id>.md   (frontmatter only, for accessed)

Writes:
    .claude/skills/<slug>/sources.md

The output is grouped by source class (official-docs, video, article,
book, paper, repo) and includes an explicit banner declaring the file is
an audit ledger and is not used by the skill at runtime.

Idempotent: overwrites the file each run with current data.

Usage:
    python populate_sources.py <slug>
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from pathlib import Path


CLASS_ORDER = [
    ("official-docs", "Official documentation"),
    ("video", "Videos / talks"),
    ("article", "Articles / blog posts"),
    ("book", "Books"),
    ("paper", "Papers"),
    ("repo", "Repositories"),
]
CLASS_LABEL = dict(CLASS_ORDER)
CLASS_FALLBACK = "Other"

FRONTMATTER_RE = re.compile(r"^---\s*\n(?P<body>.*?)\n---", re.DOTALL)
FIELD_RE = re.compile(r"^(?P<key>[A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(?P<val>.*?)\s*$", re.MULTILINE)


def today() -> str:
    return _dt.date.today().isoformat()


def parse_notes_frontmatter(notes_path: Path) -> dict[str, str]:
    """Return key→value map from the YAML-ish frontmatter. Best-effort: we
    don't import pyyaml since the rest of the codebase avoids it."""
    if not notes_path.exists():
        return {}
    text = notes_path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}
    out: dict[str, str] = {}
    for fm in FIELD_RE.finditer(m.group("body")):
        key = fm.group("key").strip()
        val = fm.group("val").strip()
        # Strip simple quotes
        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]
        if val.lower() == "null":
            val = ""
        out[key] = val
    return out


def lookup_accessed(workspace: Path, source_id: str) -> tuple[str, bool]:
    """Return (accessed_date, notes_pending)."""
    notes_path = workspace / "notes" / f"{source_id}.md"
    fm = parse_notes_frontmatter(notes_path)
    status = fm.get("status", "")
    accessed = fm.get("accessed", "")
    pending = (status == "needs-paste") or (not notes_path.exists())
    return accessed, pending


def render_entry(source: dict, accessed: str, pending: bool) -> str:
    sid = source.get("id", "src-?")
    title = source.get("title") or "(untitled)"
    url = source.get("url") or ""
    author = source.get("author") or "n/a"
    published = source.get("published_date") or "n/a"

    pending_marker = " _(notes pending)_" if pending else ""

    lines = [
        f"### {sid} — {title}{pending_marker}",
        f"- URL: {url}",
        f"- Author: {author}",
        f"- Published: {published}",
        f"- Accessed: {accessed or 'n/a'}",
    ]
    return "\n".join(lines)


def render_sources_md(slug: str, sources: list[dict], workspace: Path) -> str:
    today_str = today()

    grouped: dict[str, list[dict]] = {}
    pending_counts: dict[str, int] = {}
    for s in sources:
        cls = s.get("type", CLASS_FALLBACK)
        grouped.setdefault(cls, []).append(s)

    parts: list[str] = []
    parts.append(
        "# Sources used to build this skill\n\n"
        "This file is an **audit ledger** of every source consulted to build\n"
        "this skill. It is **not used by the skill at runtime** and is **not\n"
        "referenced** by `SKILL.md` or any file under `references/`. It exists\n"
        "so a reviewer can see which sources informed this skill's content.\n"
        f"\n_Generated: {today_str} for slug `{slug}`._\n\n"
        f"_Total sources: {len(sources)}._"
    )

    for cls, label in CLASS_ORDER:
        if cls not in grouped:
            continue
        bucket = sorted(
            grouped[cls],
            key=lambda s: int(re.match(r"src-(\d+)", s.get("id", "src-0")).group(1))
            if re.match(r"src-(\d+)", s.get("id", "")) else 0,
        )
        parts.append(f"\n## {label}\n")
        for s in bucket:
            accessed, pending = lookup_accessed(workspace, s.get("id", ""))
            if pending:
                pending_counts[cls] = pending_counts.get(cls, 0) + 1
            parts.append(render_entry(s, accessed, pending) + "\n")

    # Anything in unknown classes goes to "Other"
    other_buckets = [c for c in grouped if c not in CLASS_LABEL]
    if other_buckets:
        parts.append(f"\n## {CLASS_FALLBACK}\n")
        for cls in other_buckets:
            for s in grouped[cls]:
                accessed, pending = lookup_accessed(workspace, s.get("id", ""))
                parts.append(render_entry(s, accessed, pending) + "\n")

    return "\n".join(parts) + "\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Generate .claude/skills/<slug>/sources.md as a flat audit ledger."
    )
    parser.add_argument("slug", help="kebab-case topic slug")
    args = parser.parse_args(argv)

    project_root = Path.cwd()
    workspace = project_root / "research-workspace" / args.slug
    sources_final = workspace / "sources-final.json"
    output_skill_dir = project_root / ".claude" / "skills" / args.slug
    output_path = output_skill_dir / "sources.md"

    if not sources_final.exists():
        print(f"ERROR: {sources_final} not found", file=sys.stderr)
        return 2

    try:
        doc = json.loads(sources_final.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ERROR: failed to parse {sources_final}: {e}", file=sys.stderr)
        return 2

    sources = doc.get("sources", [])
    if not isinstance(sources, list):
        print(f"ERROR: {sources_final} 'sources' is not a list", file=sys.stderr)
        return 2

    output_skill_dir.mkdir(parents=True, exist_ok=True)
    md = render_sources_md(args.slug, sources, workspace)
    output_path.write_text(md, encoding="utf-8")

    # Per-class breakdown for stdout
    counts: dict[str, int] = {}
    pending_total = 0
    for s in sources:
        cls = s.get("type", CLASS_FALLBACK)
        counts[cls] = counts.get(cls, 0) + 1
        _, pending = lookup_accessed(workspace, s.get("id", ""))
        if pending:
            pending_total += 1

    rel = output_path.relative_to(Path.cwd())
    print(f"Wrote {rel}")
    print(f"  total sources:   {len(sources)}")
    if pending_total:
        print(f"  notes pending:   {pending_total}")
    for cls, n in sorted(counts.items()):
        label = CLASS_LABEL.get(cls, f"{CLASS_FALLBACK} ({cls})")
        print(f"  {label}: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
