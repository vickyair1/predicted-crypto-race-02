"""Grader entrypoint: hand the bind manifest to the output folder.

The live trader runs elsewhere (bot.py, own infrastructure); this program
only delivers PREDICTED.json. Every path is anchored to this file's own
directory, so the working directory the grader starts in never matters.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

MANIFEST_NAME = "PREDICTED.json"


def manifest_source():
    beside_me = os.path.join(HERE, MANIFEST_NAME)
    if os.path.isfile(beside_me):
        return beside_me
    bot_root = os.environ.get("MAKEFUN_BOT_DIR", "/bot")
    fallback = os.path.join(bot_root, MANIFEST_NAME)
    if os.path.isfile(fallback):
        return fallback
    raise FileNotFoundError(
        "bind manifest missing beside the program and under " + bot_root
    )


def deliver():
    destination_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(destination_dir, exist_ok=True)
    try:
        os.chmod(destination_dir, 0o755)
    except OSError:
        pass
    with open(manifest_source(), "rb") as handle:
        payload = handle.read()
    destination = os.path.join(destination_dir, MANIFEST_NAME)
    with open(destination, "wb") as handle:
        handle.write(payload)
    os.chmod(destination, 0o644)
    return destination


if __name__ == "__main__":
    print("bind manifest delivered to", deliver())
