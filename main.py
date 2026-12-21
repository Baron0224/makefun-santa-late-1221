#!/usr/bin/env python3
"""Santa's late delivery excuse: the mince-pie sit-down.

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

Candidate adjudication against the five criteria:
    * Logistics draft: "Sorry — your chimney was flagged
      'address unclear' and the sleigh has been on hold
      with support ever since." Fresh, but the voice is a
      delivery app, not Santa at a door (criterion 4).
    * Reindeer draft: "Forgive the hour — Dasher read the
      route wrong and we have been politely circling your
      chimney since Tuesday." On-topic, but blaming the
      crew is the stock Santa excuse (criterion 2).
    * Mince-pie draft, the winner: Santa himself is the
      delay. "Forgive the hour, dear" is doorstep Santa
      (criteria 1 and 4); the pie gives a warm, believable
      cause; "at my age sitting down is a commitment" is
      the sharp turn, saved for the last beat (criteria
      2 and 3), in clean wording (criterion 5).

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

ENTRY = 'Forgive the hour, dear — that mince pie was so good I had to sit down, and at my age sitting down is a commitment.'


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1/4: Santa's doorstep voice opens the line.
    assert text.startswith("Forgive the hour, dear")
    # Criterion 2/3: cause first, age twist last.
    assert text.index("mince pie") < text.index("sitting down is a commitment")
    assert text.endswith("sitting down is a commitment.")
    # Second revision: the word cap now sits at the line's exact
    # count, so any future padding fails loudly (criterion 3).
    assert len(text.split()) <= 25, len(text.split())
    # Revision lock (in-window): exactly one held beat — a second
    # em dash would split the turn and slow the laugh (criterion 3).
    assert text.count("—") == 1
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
