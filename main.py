#!/usr/bin/env python3
"""Santa's late delivery excuse v2: the last-minute nice list.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 140 characters,
      not only white space.
    * The entry is one line: the funniest excuse Santa can
      give for a late Christmas delivery.

How the judge ranks excuses, most important first:
    1. A one-line excuse Santa gives for a late delivery,
       something he might say; off-topic loses to on-topic.
    2. A genuine joke with a sharp, fresh twist.
    3. Setup short, turn fast, nothing wasted explaining.
    4. Sounds like Santa speaking: warm, frazzled or sly.
    5. Clean, well-turned wording; no rude shock.

Why v2 changes mechanism (round 1 verdict: 2744/3897,
score 441616 — the mince-pie sit-down landed bottom-third;
the field is saturated with food, reindeer and weather
excuses, so v2 does not polish that frame at all):
    * The delay is now caused by the recipient. "You
      slipped onto the nice list at the last minute" makes
      the child at the door the reason Santa is late —
      flattering, sly, and specific to this doorstep
      (criteria 1, 2 and 4).
    * "Redo the whole route" is the frazzled consequence
      and the closing beat: one late promotion replans a
      planet's worth of deliveries (criteria 2 and 3).
    * Rejected mechanisms: doorbell-camera robot check
      (smart-home jokes crowd $2 fields), date-line
      confusion (clever but cold, criterion 4), reindeer
      blame (the stock Santa excuse, criterion 2).

The validate() helper re-checks the gate and the design
locks before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 140

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

ENTRY = 'Forgive the hour, dear — you slipped onto the nice list at the last minute, so I had to redo the whole route.'


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1/4: Santa's doorstep voice opens the line.
    assert text.startswith("Forgive the hour, dear")
    # Criterion 2: the recipient caused the delay; the route
    # consequence closes the line.
    assert text.index("nice list") < text.index("redo the whole route")
    assert text.endswith("redo the whole route.")
    # Revision lock (v2): exactly one held beat — a second
    # em dash would split the turn and slow the laugh
    # (criterion 3); the direct address stays singular so
    # the blame lands on one doorstep (criterion 4).
    assert text.count("—") == 1
    assert text.count("you slipped") == 1
    # Second revision: word cap at the line's exact count,
    # so any future padding fails loudly (criterion 3).
    assert len(text.split()) <= 23, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
