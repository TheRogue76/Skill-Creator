#!/usr/bin/env python3
"""Validate the citation chain for a research run.

Reads:
    research-workspace/<slug>/        build artifacts (notes, synthesis)
    .claude/skills/<slug>/            the deliverable skill

Enforces the build-chain provenance and the output-skill-is-citation-free
rule:

1. UPSTREAM CHAIN (research-workspace/<slug>/notes/*.md and synthesis.md):
   - Every (SRC: <id> ...) marker resolves to an id in sources-final.json.
   - Every claim-shaped sentence in synthesis.md carries a citation
     marker (or sits inside a [NEEDS-SOURCE] block).

2. OUTPUT SKILL (.claude/skills/<slug>/SKILL.md and references/*.md):
   - Must NOT contain (SRC: ...) markers.
   - Must NOT contain [^src-N] footnote refs.
   - Must NOT link to sources.md.
   Any leftover marker is flagged because the skill-author should have
   stripped them.

3. SOURCES LEDGER (.claude/skills/<slug>/sources.md):
   - Should mention every src-N id from sources-final.json (so the audit
     ledger is complete). Missing ids are warnings.

Errors fail the run (exit 1). Warnings are surfaced for human review but
do not affect the exit code unless --strict.

Usage:
    python validate_citations.py <slug>
    python validate_citations.py <slug> --strict
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


SRC_MARKER_RE = re.compile(r"\(SRC:\s*(src-\d+)\b[^)]*\)")
FOOTNOTE_RE = re.compile(r"\[\^(src-\d+)\]")
INLINE_LINK_RE = re.compile(r"sources\.md#(src-\d+)")
NEEDS_SOURCE_RE = re.compile(r"\[NEEDS-SOURCE\]")

CODE_BLOCK_FENCE_RE = re.compile(r"^\s*```")
INLINE_CODE_RE = re.compile(r"`[^`]*`")

CLAIM_VERBS = {
    "is", "are", "was", "were",
    "must", "should",
    "uses", "use", "requires", "require",
    "prevents", "prevent", "allows", "allow",
    "enables", "enable", "ensures", "ensure",
    "means", "implies", "imply",
}

HEDGE_PHRASES = [
    "as is well known",
    "as is widely known",
    "it is widely accepted",
    "generally,",
    "typically,",
    "obviously,",
    "of course,",
    "most developers",
    "in practice,",
]


def strip_code_blocks(text: str) -> str:
    out_lines = []
    in_fence = False
    for line in text.splitlines():
        if CODE_BLOCK_FENCE_RE.match(line):
            in_fence = not in_fence
            out_lines.append("")
            continue
        if in_fence:
            out_lines.append("")
            continue
        out_lines.append(INLINE_CODE_RE.sub("", line))
    return "\n".join(out_lines)


def strip_needs_source_blocks(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    skip_until_blank = False
    for line in lines:
        if NEEDS_SOURCE_RE.search(line):
            j = len(out) - 1
            while j >= 0 and out[j].strip():
                out[j] = ""
                j -= 1
            skip_until_blank = True
            out.append("")
            continue
        if skip_until_blank:
            if not line.strip():
                skip_until_blank = False
            out.append("")
            continue
        out.append(line)
    return "\n".join(out)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def is_claim_sentence(sentence: str) -> bool:
    words = re.findall(r"[A-Za-z']+", sentence.lower())
    return any(w in CLAIM_VERBS for w in words)


def has_citation(sentence: str) -> bool:
    return bool(SRC_MARKER_RE.search(sentence) or FOOTNOTE_RE.search(sentence))


def find_hedges(text: str) -> list[tuple[int, str]]:
    out = []
    lower = text.lower()
    for phrase in HEDGE_PHRASES:
        idx = 0
        while True:
            i = lower.find(phrase, idx)
            if i == -1:
                break
            line_no = lower.count("\n", 0, i) + 1
            window = text[i : i + 120]
            if not (
                SRC_MARKER_RE.search(window)
                or FOOTNOTE_RE.search(window)
            ):
                out.append((line_no, phrase))
            idx = i + len(phrase)
    return out


def validate_upstream_marker_ids(
    path: Path,
    valid_ids: set[str],
) -> list[str]:
    """For notes/synthesis: every SRC marker id must be in valid_ids."""
    errors: list[str] = []
    raw = path.read_text(encoding="utf-8")
    for m in SRC_MARKER_RE.finditer(raw):
        sid = m.group(1)
        if sid not in valid_ids:
            line_no = raw.count("\n", 0, m.start()) + 1
            errors.append(
                f"{path}:{line_no}: unresolved citation id {sid} (not in sources-final.json)"
            )
    return errors


def validate_synthesis_claims(path: Path) -> list[str]:
    """Every claim-shaped sentence in synthesis.md needs a citation marker
    or must sit inside a [NEEDS-SOURCE] block."""
    warnings: list[str] = []
    raw = path.read_text(encoding="utf-8")
    cleaned = strip_needs_source_blocks(strip_code_blocks(raw))
    for line_no, line in enumerate(cleaned.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith(">"):
            continue
        if stripped.startswith("- ") or stripped.startswith("* "):
            content = stripped[2:]
            if is_claim_sentence(content) and not has_citation(content):
                warnings.append(
                    f"{path}:{line_no}: unsourced claim-shaped bullet — '{content[:80]}...'"
                )
            continue
        for sentence in split_sentences(stripped):
            if is_claim_sentence(sentence) and not has_citation(sentence):
                warnings.append(
                    f"{path}:{line_no}: unsourced claim-shaped sentence — '{sentence[:80]}...'"
                )
    for line_no, phrase in find_hedges(raw):
        warnings.append(
            f"{path}:{line_no}: vague hedge '{phrase}' without nearby citation"
        )
    return warnings


def validate_output_skill_citation_free(path: Path) -> list[str]:
    """SKILL.md and references/*.md should NOT contain citation markers.
    Returns a list of warnings (one per leaked marker)."""
    warnings: list[str] = []
    raw = path.read_text(encoding="utf-8")
    for m in SRC_MARKER_RE.finditer(raw):
        line_no = raw.count("\n", 0, m.start()) + 1
        warnings.append(
            f"{path}:{line_no}: leaked (SRC: {m.group(1)} ...) marker — should be stripped from output skill"
        )
    for m in FOOTNOTE_RE.finditer(raw):
        line_no = raw.count("\n", 0, m.start()) + 1
        warnings.append(
            f"{path}:{line_no}: leaked footnote ref [^{m.group(1)}] — should be stripped from output skill"
        )
    for m in INLINE_LINK_RE.finditer(raw):
        line_no = raw.count("\n", 0, m.start()) + 1
        warnings.append(
            f"{path}:{line_no}: link into sources.md (#{m.group(1)}) — sources.md is audit-only, do not link from operational files"
        )
    return warnings


def validate_sources_md_complete(
    sources_md: Path,
    valid_ids: set[str],
) -> list[str]:
    """Audit ledger should mention every id from sources-final.json.
    Missing ids are warnings (the skill is operational without them, but
    the audit trail is incomplete)."""
    if not sources_md.exists():
        return [f"{sources_md}: not found — run populate_sources.py to generate it"]
    raw = sources_md.read_text(encoding="utf-8")
    found: set[str] = set()
    for m in re.finditer(r"\bsrc-\d+\b", raw):
        found.add(m.group(0))
    missing = sorted(valid_ids - found, key=lambda s: int(s.split("-")[1]))
    if missing:
        return [
            f"{sources_md}: missing ids in audit ledger: {', '.join(missing)}"
        ]
    return []


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the citation chain for a research run."
    )
    parser.add_argument("slug", help="kebab-case topic slug")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors (exit non-zero on any warning).",
    )
    args = parser.parse_args(argv)

    project_root = Path.cwd()
    workspace = project_root / "research-workspace" / args.slug
    sources_final = workspace / "sources-final.json"
    notes_dir = workspace / "notes"
    synthesis = workspace / "synthesis.md"
    output_skill = project_root / ".claude" / "skills" / args.slug
    output_sources = output_skill / "sources.md"

    if not sources_final.exists():
        print(f"ERROR: {sources_final} not found", file=sys.stderr)
        return 2

    sources_doc = json.loads(sources_final.read_text(encoding="utf-8"))
    valid_ids = {s["id"] for s in sources_doc.get("sources", [])}
    if not valid_ids:
        print(
            f"ERROR: {sources_final} has no sources — nothing to validate",
            file=sys.stderr,
        )
        return 2

    all_errors: list[str] = []
    all_warnings: list[str] = []

    # Upstream chain — notes/*.md
    notes_files: list[Path] = sorted(notes_dir.glob("*.md")) if notes_dir.exists() else []
    for nf in notes_files:
        errs = validate_upstream_marker_ids(nf, valid_ids)
        all_errors.extend(errs)

    # Upstream chain — synthesis.md
    synthesis_present = synthesis.exists()
    if synthesis_present:
        all_errors.extend(validate_upstream_marker_ids(synthesis, valid_ids))
        all_warnings.extend(validate_synthesis_claims(synthesis))

    # Output skill — SKILL.md and references/*.md should be citation-free
    output_md_files: list[Path] = []
    skill_md = output_skill / "SKILL.md"
    if skill_md.exists():
        output_md_files.append(skill_md)
    refs_dir = output_skill / "references"
    if refs_dir.exists():
        output_md_files.extend(sorted(refs_dir.glob("*.md")))
    for of in output_md_files:
        all_warnings.extend(validate_output_skill_citation_free(of))

    # Sources ledger completeness
    if output_skill.exists():
        ledger_warnings = validate_sources_md_complete(output_sources, valid_ids)
        all_warnings.extend(ledger_warnings)

    # Report
    print(f"Researcher slug: {args.slug}")
    print(f"  Valid source ids:           {len(valid_ids)}")
    print(f"  Notes files validated:      {len(notes_files)}")
    print(f"  synthesis.md present:       {'yes' if synthesis_present else 'no (skipped)'}")
    print(f"  Output skill files checked: {len(output_md_files)}")
    print(f"  Errors:   {len(all_errors)}")
    print(f"  Warnings: {len(all_warnings)}")

    if all_errors:
        print("\nERRORS:")
        for e in all_errors:
            print(f"  {e}")

    if all_warnings:
        print("\nWARNINGS (review):")
        for w in all_warnings:
            print(f"  {w}")

    if all_errors:
        return 1
    if args.strict and all_warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
