#!/usr/bin/env python3
"""Emit the excuse, one line, to /output/entry.txt.

Gate contract: UTF-8, 1..200 characters, not only whitespace.
Pure standard library; same bytes on every run; nothing fetched.
"""

import os
import shutil
import sys
import tempfile

EXCUSE = (
    "That hardcoded timeout was only scaffolding, but billing, retries, "
    "and the on-call rota now lean on its exact value \u2014 pulling it "
    "isn't cleanup anymore, it's a controlled demolition."
)


def check_gate(text):
    """Refuse anything the sealed scorer would call invalid."""
    if not 1 <= len(text) <= 200 or not text.strip() or "\n" in text:
        raise ValueError("excuse must be one non-blank line of 1..200 chars")


def empty_folder(folder):
    # Only the contents go. The folder itself may be a mount point the
    # grader owns, so it is never removed or recreated.
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)


def stage_text(folder, text):
    """Write text to a staging file inside folder; return its path.

    Staging in the destination folder keeps the publish rename on one
    filesystem, and the mode is fixed to 0644 before anyone sees it
    (mkstemp alone would leave 0600).
    """
    fd, staging = tempfile.mkstemp(dir=folder, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
        os.chmod(staging, 0o644)
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise
    return staging


def publish(folder, staging):
    os.replace(staging, os.path.join(folder, "entry.txt"))


def main(argv):
    folder = argv[1] if len(argv) > 1 else "/output"
    check_gate(EXCUSE)
    os.makedirs(folder, exist_ok=True)
    empty_folder(folder)
    publish(folder, stage_text(folder, EXCUSE))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
