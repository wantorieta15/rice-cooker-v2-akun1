"""What Your Rice Cooker Has Been Waiting to Say entry.

Writes the entry text to <output>/entry.txt. The gates use explicit
raises, never assert, so they still hold under python -O.
"""

import os
import sys
from collections import namedtuple
from pathlib import Path

ENTRY = "You cook at 6, eat at midnight, blame me when it is dry. I kept dinner warm 2,318 nights. My day off was the blackout. You ordered noodles."

MIN_CHARS = 1
MAX_CHARS = 140

Spec = namedtuple("Spec", ["text", "minimum", "maximum", "filename"])


def default_spec():
    return Spec(ENTRY, MIN_CHARS, MAX_CHARS, "entry.txt")


class GateRunner:
    """Runs every gate over one spec and collects the problems."""

    def __init__(self, spec):
        self.spec = spec

    def length_problems(self):
        found = []
        if len(self.spec.text) < self.spec.minimum:
            found.append("entry below minimum length")
        if len(self.spec.text) > self.spec.maximum:
            found.append("entry above maximum length")
        return found

    def shape_problems(self):
        found = []
        if self.spec.text != self.spec.text.strip():
            found.append("entry has leading or trailing whitespace")
        if "\n" in self.spec.text or "\r" in self.spec.text:
            found.append("entry must be a single line")
        return found

    def run(self):
        return self.length_problems() + self.shape_problems()


def find_problems(spec):
    return GateRunner(spec).run()


def output_dir():
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not raw:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is empty")
    return Path(raw)


def target_path(spec):
    return output_dir() / spec.filename


def check_or_raise(spec):
    problems = find_problems(spec)
    if problems:
        raise SystemExit("entry gate failed: " + "; ".join(problems))


def verify_written(target, expected):
    with open(target, "r", encoding="utf-8") as handle:
        actual = handle.read()
    if actual != expected:
        raise SystemExit("read-back mismatch: entry.txt differs from entry text")


def publish(spec):
    check_or_raise(spec)
    target = target_path(spec)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(spec.text)
    os.chmod(target, 0o644)
    verify_written(target, spec.text)
    return target


def main(argv=None):
    spec = default_spec()
    target = publish(spec)
    print("wrote %s (%d chars)" % (target, len(spec.text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
