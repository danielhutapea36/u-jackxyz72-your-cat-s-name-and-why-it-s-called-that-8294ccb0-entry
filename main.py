#!/usr/bin/env python3
"""Your Cat's Name and Why It's Called That: One Line.

Writes a single line of plain text -- a cat's name and the story behind
it -- to entry.txt in the output directory, after checking it against
the bounty's gate (UTF-8 text, 1 to 280 characters, a single line, more
than whitespace).

Run:
    python3 main.py                # writes entry.txt
    python3 main.py --self-test    # exercise the gate on test cases
"""

import hashlib
import os
import sys

# The entry: one line, name plus the reason behind it.
CAT_LINE = (
    "We named him Extension Cord because he's always underfoot, "
    "always in the way, and nothing in the house works without him."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 280


def gate_problems(text):
    """Return a list of gate failures for `text` (empty means it passes)."""
    problems = []
    if not isinstance(text, str):
        return ["not text"]
    if len(text) < GATE_MIN_CHARS:
        problems.append("empty: shorter than 1 character")
    if len(text) > GATE_MAX_CHARS:
        problems.append(
            "too long: %d characters, gate allows at most %d"
            % (len(text), GATE_MAX_CHARS)
        )
    if text.strip() == "":
        problems.append("only whitespace")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not valid text")
    return problems


def output_dir():
    """Directory to write entry.txt into.

    The grading sandbox mounts /output; locally, MAKEFUN_OUTPUT_DIR
    overrides it, and a plain run falls back to ./output.
    """
    wanted = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(wanted, exist_ok=True)
        probe = os.path.join(wanted, ".write-probe")
        with open(probe, "w") as handle:
            handle.write("ok")
        os.remove(probe)
        return wanted
    except OSError:
        local = os.path.join(os.getcwd(), "output")
        os.makedirs(local, exist_ok=True)
        return local


def write_entry(directory=None):
    """Gate-check CAT_LINE and write it (no trailing newline) to entry.txt."""
    problems = gate_problems(CAT_LINE)
    if problems:
        raise SystemExit("gate failed: " + "; ".join(problems))
    target_dir = directory or output_dir()
    path = os.path.join(target_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(CAT_LINE)
    digest = hashlib.sha256(CAT_LINE.encode("utf-8")).hexdigest()
    print("wrote %s (%d chars, sha256 %s)" % (path, len(CAT_LINE), digest))
    return path


def self_test():
    """Run the gate over a table of cases; exit non-zero on any surprise."""
    cases = [
        ("the entry itself", CAT_LINE, True),
        ("one character", "M", True),
        ("280 characters", "x" * 280, True),
        ("281 characters", "x" * 281, False),
        ("empty", "", False),
        ("only spaces", "   ", False),
        ("two lines", "First line\nsecond line", False),
        ("trailing newline", "Miso\n", False),
        ("name without a reason", "Miso", True),
        ("long honest line", "x" * 279 + ".", True),
    ]
    failures = 0
    for label, text, should_pass in cases:
        problems = gate_problems(text)
        passed = not problems
        ok = passed == should_pass
        print(
            "%s: %-22s expected %s, got %s%s"
            % (
                "PASS" if ok else "FAIL",
                label,
                "pass" if should_pass else "fail",
                "pass" if passed else "fail",
                "" if passed else " (%s)" % "; ".join(problems),
            )
        )
        if not ok:
            failures += 1
    # The entry itself must also survive a byte round-trip.
    encoded = CAT_LINE.encode("utf-8")
    if encoded.decode("utf-8") != CAT_LINE:
        print("FAIL: byte round-trip")
        failures += 1
    else:
        print("PASS: byte round-trip")
    print("self-test: %d/%d cases as expected" % (len(cases) + 1 - failures, len(cases) + 1))
    return 0 if failures == 0 else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    write_entry()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
