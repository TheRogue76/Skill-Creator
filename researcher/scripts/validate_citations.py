#!/usr/bin/env python3
"""Citation lint pass for an output skill.

Two checks run against every .md file under the output skill directory:

1. ID resolution: every (SRC: src-N ...) marker references an id present in
   sources-final.json. Unresolved ids are errors.

2. Unsourced claim heuristic: any sentence containing CLAIM_VERBS outside a
   code block, that does NOT carry a (SRC: ...) marker AND is not inside a
   [NEEDS-SOURCE] block, is flagged as a warning.

The skill-author should also have converted (SRC: ...) markers into inline
links / footnotes, but the raw markers are still recognized for safety.

Exits 0 when no errors. Non-zero when at least one error is found. Warnings
do not affect the exit code (they're surfaced for human review).

Usage:
    python validate_citations.py <output_skill_dir> <sources_final_json>
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


SRC_MARKER_RE = re.compile(r"\(SRC:\s*(src-\d+)\b[^)]*\)")
INLINE_LINK_RE = re.compile(r"\[(?:src-\d+)[^\]]*\]\(sources\.md#(?:src-\d+)\)")
FOOTNOTE_RE = re.compile(r"\[\^(src-\d+)\]")
NEEDS_SOURCE_RE = re.compile(r"\[NEEDS-SOURCE\]")

CODE_BLOCK_FENCE_RE = re.compile(r"^\s*```")
INLINE_CODE_RE = re.compile(r"`[^`]*`")

CLAIM_VERBS = {
    "is",
    "are",
    "was",
    "were",
    "must",
    "should",
    "uses",
    "use",
    "requires",
    "require",
    "prevents",
    "prevent",
    "allows",
    "allow",
    "enables",
    "enable",
    "ensures",
    "ensure",
    "means",
    "implies",
    "imply",
}

# Vague hedges that almost always mean an unsourced claim is being smuggled
# in. Flag separately.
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
    """Replace fenced code blocks with blank lines so they don't trip the
    sentence heuristic. Inline-code spans are also blanked out."""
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
    """A [NEEDS-SOURCE] marker on its own line (or in a section) means the
    surrounding paragraph is intentionally unsourced. Blank out the
    paragraph so the claim heuristic skips it."""
    lines = text.splitlines()
    out: list[str] = []
    skip_until_blank = False
    for line in lines:
        if NEEDS_SOURCE_RE.search(line):
            # Blank out the line and the *previous* non-blank lines back to
            # the last blank line — those belong to the same paragraph.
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
    """Cheap sentence splitter. Split on ., !, ? followed by whitespace or
    end-of-string. Good enough for the heuristic."""
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def is_claim_sentence(sentence: str) -> bool:
    words = re.findall(r"[A-Za-z']+", sentence.lower())
    return any(w in CLAIM_VERBS for w in words)


def has_citation(sentence: str) -> bool:
    return bool(
        SRC_MARKER_RE.search(sentence)
        or INLINE_LINK_RE.search(sentence)
        or FOOTNOTE_RE.search(sentence)
    )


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
            # Check if there's a citation within ~120 chars after the hedge
            window = text[i : i + 120]
            if not (
                SRC_MARKER_RE.search(window)
                or INLINE_LINK_RE.search(window)
                or FOOTNOTE_RE.search(window)
            ):
                out.append((line_no, phrase))
            idx = i + len(phrase)
    return out


def collect_md_files(root: Path) -> list[Path]:
    return sorted(root.rglob("*.md"))


def validate_file(
    path: Path,
    valid_ids: set[str],
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []

    raw = path.read_text(encoding="utf-8")

    # 1. ID resolution
    for m in SRC_MARKER_RE.finditer(raw):
        sid = m.group(1)
        if sid not in valid_ids:
            line_no = raw.count("\n", 0, m.start()) + 1
            errors.append(
                f"{path}:{line_no}: unresolved citation id {sid} (not in sources-final.json)"
            )
    for m in FOOTNOTE_RE.finditer(raw):
        sid = m.group(1)
        if sid not in valid_ids:
            line_no = raw.count("\n", 0, m.start()) + 1
            errors.append(
                f"{path}:{line_no}: unresolved footnote id {sid} (not in sources-final.json)"
            )
    for m in re.finditer(r"sources\.md#(src-\d+)", raw):
        sid = m.group(1)
        if sid not in valid_ids:
            line_no = raw.count("\n", 0, m.start()) + 1
            errors.append(
                f"{path}:{line_no}: unresolved inline-link id {sid} (not in sources-final.json)"
            )

    # 2. Unsourced claim heuristic
    cleaned = strip_needs_source_blocks(strip_code_blocks(raw))
    for line_no, line in enumerate(cleaned.splitlines(), start=1):
        # Skip headings and frontmatter-shaped lines
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith(">"):
            continue
        if stripped.startswith("- ") or stripped.startswith("* "):
            # bullet — treat the whole bullet as one sentence-ish unit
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

    # 3. Hedges without citations
    for line_no, phrase in find_hedges(raw):
        warnings.append(
            f"{path}:{line_no}: vague hedge '{phrase}' without nearby citation"
        )

    return errors, warnings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Validate citations in an output-skill directory."
    )
    parser.add_argument(
        "output_skill_dir",
        help="Path to the output skill directory (e.g. research-workspace/<slug>/output-skill)",
    )
    parser.add_argument(
        "sources_final_json",
        help="Path to sources-final.json",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors (exit non-zero on any warning).",
    )
    args = parser.parse_args(argv)

    output_dir = Path(args.output_skill_dir)
    sources_path = Path(args.sources_final_json)

    if not output_dir.is_dir():
        print(f"ERROR: {output_dir} is not a directory", file=sys.stderr)
        return 2
    if not sources_path.is_file():
        print(f"ERROR: {sources_path} not found", file=sys.stderr)
        return 2

    sources_doc = json.loads(sources_path.read_text(encoding="utf-8"))
    valid_ids = {s["id"] for s in sources_doc.get("sources", [])}
    if not valid_ids:
        print(
            f"ERROR: sources-final.json has no sources — nothing to validate against",
            file=sys.stderr,
        )
        return 2

    md_files = collect_md_files(output_dir)
    if not md_files:
        print(f"ERROR: no .md files found under {output_dir}", file=sys.stderr)
        return 2

    all_errors: list[str] = []
    all_warnings: list[str] = []
    for path in md_files:
        # sources.md is the citation list itself — skip it for the claim
        # heuristic but still validate that ids it references exist.
        # (Most lines in sources.md ARE valid because they define the ids.)
        errors, warnings = validate_file(path, valid_ids)
        all_errors.extend(errors)
        # sources.md is citation-target only — skip its claim-heuristic warnings
        if path.name != "sources.md":
            all_warnings.extend(warnings)

    print(f"Scanned {len(md_files)} markdown file(s) under {output_dir}")
    print(f"  Valid source ids: {len(valid_ids)}")
    print(f"  Errors:   {len(all_errors)}")
    print(f"  Warnings: {len(all_warnings)}")

    if all_errors:
        print("\nERRORS:")
        for e in all_errors:
            print(f"  {e}")

    if all_warnings:
        print("\nWARNINGS (review these manually):")
        for w in all_warnings:
            print(f"  {w}")

    if all_errors:
        return 1
    if args.strict and all_warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
