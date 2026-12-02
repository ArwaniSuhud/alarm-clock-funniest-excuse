"""Alarm clock excuse writer for make.fun's The Alarm Clock's Funniest Excuse.

Writes one single-line excuse, spoken by the alarm clock itself, to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output``). The line is
checked against the bounty gate first (1-100 characters, one line,
not blank, no leading or trailing whitespace), then written with no
trailing newline and read back to confirm the file holds exactly the
line. Deterministic: the same run always produces the same bytes.
Standard library only, no network.
"""

import os
import sys
import tempfile

# The excuse, spoken by the clock, in two beats: the setup (it did its
# job on time and got snoozed for it) and the punch (bureaucratic
# revenge that mirrors the owner's own sin back at them).
SETUP = "I rang at seven sharp — you snoozed me,"
PUNCH = "so I filed for overtime and slept in out of spite."
LINE = SETUP + " " + PUNCH

MAX_CHARS = 100


def check_gate(text: str) -> list:
    """Return every gate violation found in the candidate text."""
    faults = []
    if not text.strip():
        faults.append("text is blank")
    if "\n" in text or "\r" in text:
        faults.append("text spans more than one line")
    if not 1 <= len(text) <= MAX_CHARS:
        faults.append(
            "length %d outside 1-%d characters" % (len(text), MAX_CHARS)
        )
    if text != text.strip():
        faults.append("text has leading or trailing whitespace")
    if "  " in text:
        faults.append("text contains a double space")
    if "\t" in text:
        faults.append("text contains a tab character")
    if not text.endswith("."):
        faults.append("text does not end with a full stop")
    return faults


def write_atomic(text: str, path: str) -> None:
    """Write text to path atomically, with no trailing newline."""
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.replace(tmp, path)
        os.chmod(path, 0o644)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main() -> int:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    target = os.path.join(output_dir, "entry.txt")
    faults = check_gate(LINE)
    if faults:
        for fault in faults:
            print("gate failed: %s" % fault, file=sys.stderr)
        return 1
    write_atomic(LINE, target)
    with open(target, "r", encoding="utf-8", newline="") as handle:
        saved = handle.read()
    if saved != LINE:
        print("verify failed: file content differs from the line", file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(LINE), target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
