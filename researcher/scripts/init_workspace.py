#!/usr/bin/env python3
"""Scaffold a fresh research workspace for a topic slug.

Usage:
    python init_workspace.py <slug> [--prompt "<verbatim prompt>"]

Creates research-workspace/<slug>/ relative to the current working directory
(the directory you're in when you invoke the script — usually the project
root, "Skill Creator/"). Idempotent: re-running on an existing slug only
fills in missing files; it never overwrites.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import shutil
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
RESEARCHER_DIR = SCRIPT_DIR.parent
ASSETS_DIR = RESEARCHER_DIR / "assets"


def today() -> str:
    return _dt.date.today().isoformat()


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_if_missing(path: Path, content: str) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def copy_asset_if_missing(asset_name: str, dest: Path) -> bool:
    src = ASSETS_DIR / asset_name
    if not src.exists():
        print(f"WARN: asset missing at {src}", file=sys.stderr)
        return False
    if dest.exists():
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)
    return True


def init_workspace(slug: str, prompt: str | None) -> Path:
    workspace_root = Path.cwd() / "research-workspace" / slug
    workspace_root.mkdir(parents=True, exist_ok=True)

    notes_dir = workspace_root / "notes"
    notes_dir.mkdir(exist_ok=True)

    output_skill_dir = workspace_root / "output-skill"
    output_skill_dir.mkdir(exist_ok=True)
    output_refs_dir = output_skill_dir / "references"
    output_refs_dir.mkdir(exist_ok=True)
    # agents/ is intentionally NOT created — skill-author creates it only if
    # the synthesis describes a multi-step workflow worth delegating.

    # Seed references/ with placeholder files so the directory is never
    # accidentally empty. The skill-author overwrites these.
    refs_template_dir = ASSETS_DIR / "output-skill-template" / "references"
    if refs_template_dir.is_dir():
        for tpl in sorted(refs_template_dir.glob("*.md")):
            copy_asset_if_missing(
                str(tpl.relative_to(ASSETS_DIR)),
                output_refs_dir / tpl.name,
            )

    # topic.md
    topic_path = workspace_root / "topic.md"
    topic_body = f"""---
topic: <one-line topic from the user>
slug: {slug}
created: {today()}
---

# Original prompt

{prompt or "<paste the verbatim user prompt here>"}
"""
    wrote_topic = write_if_missing(topic_path, topic_body)

    # sources.json (empty starter so gatherers can append safely)
    sources_path = workspace_root / "sources.json"
    starter = {
        "topic_slug": slug,
        "generated_at": now_iso(),
        "sources": [],
    }
    wrote_sources = write_if_missing(
        sources_path,
        json.dumps(starter, indent=2) + "\n",
    )

    # sources-approved.md (rendered from template)
    approved_path = workspace_root / "sources-approved.md"
    wrote_approved = copy_asset_if_missing(
        "sources-checklist-template.md", approved_path
    )

    # output-skill template files (for skill-author to overwrite)
    output_skill_md_template = ASSETS_DIR / "output-skill-template" / "SKILL.md"
    output_sources_md_template = ASSETS_DIR / "output-skill-template" / "sources.md"
    if output_skill_md_template.exists():
        copy_asset_if_missing(
            str(output_skill_md_template.relative_to(ASSETS_DIR)),
            output_skill_dir / "SKILL.md",
        )
    if output_sources_md_template.exists():
        copy_asset_if_missing(
            str(output_sources_md_template.relative_to(ASSETS_DIR)),
            output_skill_dir / "sources.md",
        )

    # Report
    print(f"Workspace: {workspace_root}")
    print(f"  topic.md           {'created' if wrote_topic else 'exists'}")
    print(f"  sources.json       {'created' if wrote_sources else 'exists'}")
    print(f"  sources-approved.md {'created' if wrote_approved else 'exists'}")
    print(f"  notes/             ready")
    print(f"  output-skill/      ready")
    return workspace_root


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a research-workspace/<slug>/ directory."
    )
    parser.add_argument("slug", help="kebab-case topic slug")
    parser.add_argument(
        "--prompt",
        default=None,
        help="verbatim user prompt to write into topic.md",
    )
    args = parser.parse_args(argv)

    if not args.slug or not args.slug.replace("-", "").replace("_", "").isalnum():
        print(
            f"ERROR: slug '{args.slug}' should be kebab-case (alphanumerics and dashes).",
            file=sys.stderr,
        )
        return 2

    init_workspace(args.slug, args.prompt)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
