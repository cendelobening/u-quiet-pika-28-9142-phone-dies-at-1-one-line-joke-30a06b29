#!/usr/bin/env python3
"""Write one joke about a phone dying at 1% to /output/entry.txt.

Pure standard library. Deterministic: every run writes the same
UTF-8 bytes, with no trailing newline, to entry.txt in the output
directory (default /output, overridable by argv[1] or $OUTPUT_DIR
for local testing). Nothing is written into the repository directory,
so the program works when that directory is read-only.
"""

import os
import sys
import tempfile

LINE = 'At 1% I dim the screen, kill every app, and whisper "stay with me" to the phone I ignored all day at 87%.'
MAX_CHARS = 140


def encode_entry(line):
    """Validate the one-liner and return its exact UTF-8 bytes."""
    if line != line.strip() or not line:
        raise ValueError("entry must be non-empty without surrounding whitespace")
    if any(ch in line for ch in "\n\r\t"):
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError("entry exceeds %d characters" % MAX_CHARS)
    return line.encode("utf-8", errors="strict")


def write_entry(out_dir, data):
    """Atomically write data to <out_dir>/entry.txt with mode 0644."""
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_path, 0o644)
        dest = os.path.join(out_dir, "entry.txt")
        os.replace(tmp_path, dest)
        os.chmod(dest, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main(argv):
    out_dir = argv[1] if len(argv) > 1 else os.environ.get("OUTPUT_DIR") or "/output"
    write_entry(out_dir, encode_entry(LINE))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
