#!/usr/bin/env python3
"""Scaffold a research run.

Usage:
    python init_workspace.py <slug> [--prompt "<verbatim prompt>"] [--force]

Creates two directories relative to the current working directory (the
project root, where Claude is invoked):

    research-workspace/<slug>/      build artifacts (audit trail)
    .claude/skills/<slug>/          the deliverable skill (project-discoverable)

Workspace contents (build artifacts):
    topic.md              verbatim user prompt
    sources.json          all candidate sources
    sources-approved.md   user-editable checklist
    sources-final.json    parsed approved set
    notes/                one cited file per source
    synthesis.md          combined knowledge artifact
    gaps.md               coverage gaps

Output skill contents (the deliverable, project-level skill):
    SKILL.md              slim dispatch (template seeded; skill-author overwrites)
    references/           full content (placeholder files seeded)
    sources.md            audit ledger (template seeded; populate_sources.py overwrites)

Idempotent: re-running on an existing slug only fills in missing files; it
never overwrites. Use --force to allow scaffolding into a non-empty
.claude/skills/<slug>/ directory (still won't overwrite existing files).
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

RESERVED_SLUGS = {"researcher"}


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


class InitError(Exception):
    """Raised when the slug or destination is unsafe to scaffold."""


def init_workspace(slug: str, prompt: str | None, force: bool) -> tuple[Path, Path]:
    project_root = Path.cwd()
    output_skill_dir = project_root / ".claude" / "skills" / slug
    output_refs_dir = output_skill_dir / "references"

    # Pre-flight guards (run BEFORE we create any directories so a failure
    # leaves the filesystem untouched).
    if slug in RESERVED_SLUGS:
        raise InitError(
            f"slug '{slug}' is reserved (would clobber an existing skill at "
            f".claude/skills/{slug}/). Choose a different slug."
        )

    existing_skill = output_skill_dir / "SKILL.md"
    skill_already_authored = False
    if existing_skill.exists() and not force:
        try:
            head = existing_skill.read_text(encoding="utf-8")[:200]
        except OSError:
            head = ""
        if "<slug>" not in head:  # already past the template stage
            skill_already_authored = True
            print(
                f"NOTE: .claude/skills/{slug}/SKILL.md already has authored content. "
                f"Existing files will not be overwritten by scaffolding. Pass --force "
                f"to suppress this notice, or delete .claude/skills/{slug}/ for a "
                f"fresh start.",
                file=sys.stderr,
            )

    # Build artifacts: research-workspace/<slug>/
    workspace_root = project_root / "research-workspace" / slug
    workspace_root.mkdir(parents=True, exist_ok=True)
    (workspace_root / "notes").mkdir(exist_ok=True)

    output_skill_dir.mkdir(parents=True, exist_ok=True)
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

    # Output skill SKILL.md and sources.md templates (skill-author overwrites
    # SKILL.md; populate_sources.py overwrites sources.md).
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
    print(f"Workspace (build artifacts): {workspace_root.relative_to(project_root)}")
    print(f"  topic.md            {'created' if wrote_topic else 'exists'}")
    print(f"  sources.json        {'created' if wrote_sources else 'exists'}")
    print(f"  sources-approved.md {'created' if wrote_approved else 'exists'}")
    print(f"  notes/              ready")
    print(f"Output skill (deliverable): {output_skill_dir.relative_to(project_root)}")
    print(f"  SKILL.md            template seeded")
    print(f"  references/         placeholders seeded")
    print(f"  sources.md          template seeded")
    return workspace_root, output_skill_dir


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a research run: workspace + .claude/skills/<slug>/."
    )
    parser.add_argument("slug", help="kebab-case topic slug")
    parser.add_argument(
        "--prompt",
        default=None,
        help="verbatim user prompt to write into topic.md",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="scaffold even if .claude/skills/<slug>/ already has content",
    )
    args = parser.parse_args(argv)

    if not args.slug or not args.slug.replace("-", "").replace("_", "").isalnum():
        print(
            f"ERROR: slug '{args.slug}' should be kebab-case (alphanumerics and dashes).",
            file=sys.stderr,
        )
        return 2

    try:
        init_workspace(args.slug, args.prompt, args.force)
    except InitError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
