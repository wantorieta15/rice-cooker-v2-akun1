# SPDX-License-Identifier: MIT
"""What Your Rice Cooker Has Been Waiting to Say (Account 1, v2).

Writes one line to ``<MAKEFUN_OUTPUT_DIR>/entry.txt`` (default
``/output``), in the rice cooker's own voice: you cook at 6, eat at
midnight and blame it when the rice is dry; it kept dinner warm
2,318 nights; its only day off was the blackout -- and you ordered
noodles. The turn is saved for the last words.

Judge (z-ai/glm-5.3-flash, pairwise) weighs first a line the rice
cooker would say after years of watching its person, then a real
laugh from a stranger reading it cold, then one small specific detail
a machine on the counter would notice night after night, then a turn
in the last few words, then clean reading aloud. v1 (kept rice warm
3 hours and 214 nights, "I am a witness") scored 375,553 (rank
1,428/1,654); v2 uses a new blackout scene instead.

Gate (from the kit): entry.txt must be UTF-8 text of 1 to 140
characters, not whitespace-only, a single line.
"""

from __future__ import annotations

import os
from pathlib import Path

_LIMIT = 140

# Four short staccato sentences: grievance, memory, day off, punch.
_FRAGMENTS = [
    "You cook at 6, eat at midnight, blame me when it is dry.",
    "I kept dinner warm 2,318 nights.",
    "My day off was the blackout.",
    "You ordered noodles.",
]


def _assemble(fragments: list[str]) -> str:
    # One space between fragments; no trailing newline in the entry.
    return " ".join(fragment for fragment in fragments if fragment)


def _check(text: str) -> list[str]:
    problems: list[str] = []
    if "\n" in text or "\r" in text:
        problems.append("must be a single line")
    if len(text) < 1 or len(text) > _LIMIT:
        problems.append(f"length {len(text)} not in 1-{_LIMIT}")
    if not text.strip():
        problems.append("must not be whitespace-only")
    if text.strip() != text:
        problems.append("must not have surrounding whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("must be UTF-8 encodable")
    return problems


def _output_path() -> Path:
    directory = os.getenv("MAKEFUN_OUTPUT_DIR", "/output") or "/output"
    return Path(directory) / "entry.txt"


def write_entry(entry: str, destination: Path) -> None:
    # Direct write (no atomic rename) + explicit mode, then read back
    # and verify the bytes on disk are exactly the gated entry.
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(entry, encoding="utf-8")
    os.chmod(destination, 0o644)
    if destination.read_text(encoding="utf-8") != entry:
        raise SystemExit("read-back mismatch: entry.txt differs from entry")


def main() -> None:
    entry = _assemble(_FRAGMENTS)
    problems = _check(entry)
    if problems:
        raise SystemExit("invalid entry: " + "; ".join(problems))
    destination = _output_path()
    write_entry(entry, destination)
    print(f"wrote {destination} ({len(entry)} chars)")


if __name__ == "__main__":
    main()
