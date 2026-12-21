#!/usr/bin/env python3
"""Santa's late delivery excuse, v3: the customs stop.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 140 characters,
      not only white space.
    * The entry is one line: the funniest excuse for Santa's
      late delivery, in Santa's own voice.

How the judge ranks excuses, most important first:
    1. One funny line, Santa's excuse for being late, in
       Santa's voice; anything else loses.
    2. The punchline lands hard and fast on first read.
    3. Specific and surprising, not a stock Santa gag.
    4. Santa sounds earnest — a man reporting a delay, not
       a comedian working a room.
    5. One sentence, one breath; every word earns its place.

Round feedback driving this revision:
    * v1, "The mince-pie sit-down" (he stopped for the
      mince pies), scored 441616, rank 2744/3897 in round 1.
    * v2, "The last-minute nice list" (a recipient's
      last-minute promotion to the nice list forced a
      whole-route redo), scored 421577, rank 1859/4463 in
      round 2. Both versions blame logistics: a stop, a
      reroute. The field is full of route jokes — traffic,
      weather, a tired reindeer — so v3 changes mechanism,
      not wording. Santa is not late because the journey
      went wrong. He is late because an authority stopped
      him, and the thing that stopped him is the most
      Santa-specific cargo there is: the list.

Candidate adjudication, one per mechanism family:
    * Gig-economy draft: "Sorry I'm late — your house was
      4.9 stars, but the app kept surging me to nicer
      neighborhoods first." The surge gag is sharp, but it
      makes Santa a contractor who skipped the poor on
      purpose; the earnestness curdles into cynicism
      (criterion 4), and gig-Santa is a crowded shelf
      (criterion 3).
    * Reindeer-union draft: "Sorry, the reindeer unionized
      at midnight and I'm now contractually barred from
      landing until their carrot breaks are in writing."
      "Carrot breaks in writing" is a real laugh, but the
      setup spends half the line on labor law before the
      punchline arrives (criteria 2 and 5).
    * Doorbell-camera draft: "I'd have been on time, but
      your doorbell camera flagged me as a porch pirate,
      so I waited in the bushes until the motion alerts
      stopped." Specific, modern, visual — the strongest
      runner-up. It loses on the last beat: waiting out
      alerts is a shrug of an ending, and the joke is
      about the house's tech, not about Santa
      (criteria 2 and 3).
    * Time-zone draft: "Technically I'm not late: I
      delivered at midnight North Pole time, and your
      timezone's complaint has been noted and filed." A
      legal technicality is a mechanism, but "noted and
      filed" is office humor in a red suit; nothing in
      it could only happen to Santa (criterion 3).
    * Customs draft, the winner: "Sorry I'm late —
      customs flagged the sleigh for eight undeclared
      reindeer and one very suspicious list of children's
      addresses." Santa opens with a plain apology, the
      way a man reports a delay (criterion 4). The stop
      is compliance, not logistics — a clean break from
      v1 and v2 (criterion 3). The charge sheet escalates
      in two beats: eight undeclared reindeer is funny,
      and then the naughty-and-nice list, the most
      innocent object in Christmas, is reframed as
      evidence. That reframe is the punchline and it
      lands on the last word (criterion 2). One sentence,
      127 characters (criterion 5).

Why the winner's exact wording is locked:
    * "Sorry I'm late" — no throat-clearing, no "ho ho".
      The apology is the earnest voice, and it puts the
      excuse under way in three words.
    * "flagged the sleigh" — customs flags vehicles, not
      men; the sleigh takes the stop so Santa can stay
      the reporter of it.
    * "eight undeclared reindeer" — the count is the
      joke's paperwork: someone counted. Nine would
      invite the Rudolph argument; eight is the team.
    * "one very suspicious list" — "very" is the
      officer's word, quoted. Santa does not find it
      suspicious; he is relaying the charge.
    * "children's addresses" must end the line. It is
      the reframe: centuries of deliveries, read back
      as a document no innocent man carries.

The validate() helper re-checks the gate and the design
locks before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 140

# --- Filesystem constants ---
OUTPUT_DIR_ENV = "MAKEFUN_OUTPUT_DIR"
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
TEXT_ENCODING = "utf-8"

# --- Content constants ---
APOLOGY = "Sorry I'm late"
THE_STOP = "customs flagged the sleigh"
FIRST_CHARGE = "eight undeclared reindeer"
SECOND_CHARGE = "one very suspicious list"
PUNCHLINE = "children's addresses"

ENTRY = (
    "Sorry I'm late — customs flagged the sleigh for eight "
    "undeclared reindeer and one very suspicious list of "
    "children's addresses."
)


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 4: the plain apology opens the line, in Santa's voice.
    assert text.startswith(APOLOGY)
    # Criteria 2 and 3: stop, then the two charges in escalation
    # order — the list must be the last thing the reader meets.
    assert THE_STOP in text and FIRST_CHARGE in text and SECOND_CHARGE in text
    assert text.index(APOLOGY) < text.index(THE_STOP)
    assert text.index(THE_STOP) < text.index(FIRST_CHARGE)
    assert text.index(FIRST_CHARGE) < text.index(SECOND_CHARGE)
    assert text.index(SECOND_CHARGE) < text.index(PUNCHLINE)
    assert text.endswith(PUNCHLINE + ".")
    # Criterion 5: one sentence, one breath.
    assert text.count(".") == 1 and text.endswith(".")
    assert len(text.split()) <= 24, len(text.split())
    assert "!" not in text and "?" not in text and ";" not in text
    # No v1/v2 mechanism survives: no mince pies, no route redo,
    # no nice-list promotion, no traffic or weather stock.
    lowered = text.lower()
    for stock in ("mince", "route", "nice list", "traffic",
                  "weather", "fog", "tired", "chimney", "ho ho"):
        assert stock not in lowered, stock
    return text


def resolve_output_dir():
    """Honor MAKEFUN_OUTPUT_DIR, else /output, else ./output."""
    env_dir = os.environ.get(OUTPUT_DIR_ENV)
    if env_dir:
        return env_dir
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, then rename into place."""
    os.makedirs(directory, exist_ok=True)
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    os.replace(staging, destination)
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
