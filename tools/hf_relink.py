"""Rebuild a Hugging Face model cache whose links no longer resolve.

    python tools/hf_relink.py BAAI/bge-large-en-v1.5 BAAI/bge-reranker-v2-m3
    export HF_HUB_CACHE=~/.cache/hf_resolved/hub HF_HUB_OFFLINE=1

The hub cache keeps each model file once under `blobs/` and links to it from
`snapshots/<revision>/`. On this machine the cache lives on an NTFS drive, and
on 2026-11-22 those links were found reading back as 112-byte files that start
`IntxLNK` (the link written as a file the mounted driver does not follow), so
the embedder failed parsing its own `config.json` as JSON. Seven tests and
every command that embeds went down with it.

This reads each such file's target and makes a real link to the blob in a
cache on the home disk. Nothing is copied and the original cache is left as it
is; the weights stay where they were.
"""

from __future__ import annotations

import os
import sys

SOURCE = os.path.realpath(os.path.expanduser(os.environ.get("HF_SOURCE_CACHE", "~/.cache/huggingface/hub")))
TARGET = os.path.expanduser("~/.cache/hf_resolved/hub")
MARK = b"IntxLNK\x01"


def relink(model: str) -> tuple[int, int]:
    folder = "models--" + model.replace("/", "--")
    made = missing = 0
    for root, _, files in os.walk(os.path.join(SOURCE, folder, "snapshots")):
        relative = os.path.relpath(root, SOURCE)
        os.makedirs(os.path.join(TARGET, relative), exist_ok=True)
        for name in files:
            path = os.path.join(root, name)
            with open(path, "rb") as handle:
                head = handle.read(1024)
            real = path
            if head.startswith(MARK):
                real = os.path.normpath(os.path.join(root, head[len(MARK):].decode("utf-16-le")))
            if not os.path.exists(real):
                missing += 1
                continue
            link = os.path.join(TARGET, relative, name)
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(real, link)
            made += 1
    refs = os.path.join(SOURCE, folder, "refs")
    if os.path.isdir(refs):
        os.makedirs(os.path.join(TARGET, folder, "refs"), exist_ok=True)
        for name in os.listdir(refs):
            link = os.path.join(TARGET, folder, "refs", name)
            if not os.path.lexists(link):
                os.symlink(os.path.join(refs, name), link)
    return made, missing


if __name__ == "__main__":
    for model in sys.argv[1:] or ["BAAI/bge-large-en-v1.5", "BAAI/bge-reranker-v2-m3"]:
        made, missing = relink(model)
        print(f"{model}: {made} files linked, {missing} whose blob is missing")
    print(f"export HF_HUB_CACHE={TARGET} HF_HUB_OFFLINE=1")
