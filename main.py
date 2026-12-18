#!/usr/bin/env python3
"""Emit the entry for the JSON Cleanup Sprint bounty.

The entry itself is the text of a Node.js 22 program (standard library
only) that reads a JSON array of objects from stdin, keeps the first
record for each id, sorts the survivors by ascending numeric id, and
writes the resulting JSON array to stdout with every field preserved.

This script only writes that program text to ``/output/entry.txt``
(or ``$OUTPUT_DIR/entry.txt`` when OUTPUT_DIR is set), atomically and
with mode 0644. It does not run the program and uses no network.
"""

import os
import tempfile

# The submitted program. Kept readable rather than golfed: one pass
# indexes the first record per id in a Map, then a numeric sort.
PROGRAM = """// Keep the first record per id, then sort by numeric id.
const fs = require("node:fs");

const input = fs.readFileSync(0, "utf8").trim();
const records = input ? JSON.parse(input) : [];

const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) {
    firstById.set(record.id, record);
  }
}

// Compare numerically, never as strings. The explicit form stays
// exact even for the largest safe-integer ids.
const cleaned = [...firstById.values()].sort(
  (a, b) => (a.id > b.id) - (a.id < b.id),
);

console.log(JSON.stringify(cleaned));
"""

MAX_CHARS = 1000


def validate(text):
    """Enforce the gate: 1-1000 UTF-8 characters, not only whitespace.

    Multiline text is allowed; the entry is a whole program.
    """
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(text)}")
    text.encode("utf-8")  # raises if not encodable as UTF-8


def write_atomically(output_dir, text):
    """Write entry.txt via a temp file in the same directory.

    The temp file is created with mkstemp, forced to mode 0644 with
    fchmod before any content lands, then os.replace swaps it into
    place so readers never see a partial entry.
    """
    os.makedirs(output_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, os.path.join(output_dir, "entry.txt"))
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main():
    validate(PROGRAM)
    write_atomically(os.environ.get("OUTPUT_DIR", "/output"), PROGRAM)


if __name__ == "__main__":
    main()
