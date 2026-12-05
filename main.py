#!/usr/bin/env python3
"""The Router's Alibi - make.fun entry.

The alibi: a home WiFi router explains why it dropped the connection
at the worst possible moment. It swears it didn't drop the call on
purpose - it was simply giving the WiFi a well-earned break, and the
timing, right at the exact second it was needed most, was pure
coincidence. A router that blames its own need for rest.

This program's whole job is to deliver that one line to the harness:
it validates the line against the competition gate (non-empty, not
only whitespace, UTF-8, at most 140 characters), writes it to
``/output/entry.txt`` with no trailing newline, reads it back, and
verifies the file on disk matches the line exactly. Deterministic,
offline, Python standard library only.
"""

import os
import sys

ENTRY = (
    "I didn't drop your call \u2014 I was giving the WiFi a "
    "well-earned break, right at the exact second you needed "
    "it most."
)
LIMIT = 140  # the competition gate: at most 140 characters


def check(line: str) -> None:
    """Check the line against the gate before anything is written."""
    if not line:
        raise ValueError("entry line is empty")
    if not line.strip():
        raise ValueError("entry line is only whitespace")
    line.encode("utf-8")  # raises if the line is not valid UTF-8
    if len(line) > LIMIT:
        raise ValueError(
            f"entry line is {len(line)} characters, over the "
            f"{LIMIT}-character gate"
        )


def choose_out() -> str:
    """Return the harness output path, with a local fallback."""
    try:
        os.makedirs("/output", exist_ok=True)
        probe = os.path.join("/output", ".probe")
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("x")
        os.remove(probe)
        return os.path.join("/output", "entry.txt")
    except OSError:
        pass
    local = os.path.join(os.getcwd(), "output")
    os.makedirs(local, exist_ok=True)
    return os.path.join(local, "entry.txt")


def run() -> int:
    check(ENTRY)
    target = choose_out()
    with open(target, "w", encoding="utf-8", newline="") as handle:
        handle.write(ENTRY)
    with open(target, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != ENTRY:
        raise IOError(f"read-back mismatch in {target}")
    # Re-check the file on disk as raw bytes, not just the string in
    # memory: the judge reads bytes, so the bytes actually on disk
    # must pass the gate - a write slip fails here, not at scoring.
    with open(target, "rb") as handle:
        raw = handle.read()
    if raw.endswith(b"\n"):
        raise IOError(f"trailing newline in {target}")
    check(raw.decode("utf-8"))
    print(f"wrote {target} ({len(written)} characters, no trailing newline)")
    return 0


if __name__ == "__main__":
    sys.exit(run())
