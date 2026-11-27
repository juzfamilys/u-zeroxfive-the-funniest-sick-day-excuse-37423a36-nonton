#!/usr/bin/env python3
"""One-line sick-day excuse for the make.fun bounty.

The whole program does a single job: put one sentence, exactly as
written here, into ``entry.txt`` inside the output directory the
grader hands us through ``MAKEFUN_OUTPUT_DIR`` (``/output`` when the
variable is not set).

Nothing is imported beyond the standard library, and the sentence is
never decorated, wrapped, or given a trailing newline: the file holds
the sentence and nothing else.
"""

from __future__ import annotations

import os
import sys

# The excuse itself. One sentence, and the joke is the last clause:
# the bed is holding the worker hostage over sleep.
EXCUSE = (
    "I can't come in today - my bed has taken me hostage and refuses "
    "to release me until I've had fourteen more hours of sleep."
)

# A one-line entry is only funny if it really is one line, so the
# entry is capped at two hundred characters.
CHAR_LIMIT = 200

FILENAME = "entry.txt"
DEFAULT_DIR = "/output"


class ExcuseProblem(Exception):
    """Raised when the excuse fails any of the entry rules."""


def _complain(reason: str) -> ExcuseProblem:
    return ExcuseProblem(f"sick-day excuse rejected: {reason}")


def check_excuse(sentence: str) -> None:
    """Refuse any sentence that is not a clean single line.

    The checks, in order: the string must exist at all, it must not
    start or end with a space, it must not hide a line break anywhere,
    it must fit under the character limit, and it must finish with a
    full stop.
    """
    if sentence == "":
        raise _complain("the excuse is blank")

    if sentence.strip() != sentence:
        raise _complain("there is stray whitespace at the start or end")

    if any(ch in sentence for ch in ("\n", "\r")):
        raise _complain("the excuse spans more than one line")

    if len(sentence) > CHAR_LIMIT:
        raise _complain(
            f"{len(sentence)} characters is longer than the {CHAR_LIMIT} allowed"
        )

    if not sentence.endswith("."):
        raise _complain("the excuse does not end with a full stop")


def output_path() -> str:
    """Work out where entry.txt should live."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_DIR
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, FILENAME)


def save_excuse(sentence: str, path: str) -> bytes:
    """Write the sentence as raw bytes, then prove it landed intact.

    The file is opened in binary mode on purpose: no platform line
    ending, no trailing newline, no encoding surprise. What comes
    back from the disk is compared byte for byte with what was sent.
    """
    payload = sentence.encode("utf-8")

    with open(path, "wb") as handle:
        handle.write(payload)

    with open(path, "rb") as handle:
        stored = handle.read()

    if stored != payload:
        raise _complain("what was read back is not what was written")

    check_excuse(stored.decode("utf-8"))
    return payload


def run(argv: list[str]) -> int:
    if argv == ["--check"]:
        # Dry run: prove the sentence passes every rule without
        # touching the filesystem.
        check_excuse(EXCUSE)
        print(f"excuse OK: {len(EXCUSE)} characters, one line, ends with a period")
        return 0

    if argv:
        raise _complain(f"unknown arguments: {' '.join(argv)}")

    check_excuse(EXCUSE)
    path = output_path()
    payload = save_excuse(EXCUSE, path)
    print(f"{len(payload)} bytes written to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
