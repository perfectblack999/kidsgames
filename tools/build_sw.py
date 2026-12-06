"""Regenerate sw.js so the whole games site works offline.

Run from the repo root after adding or changing a game or audio clip:

    python3 tools/build_sw.py

It lists every page and audio file, and stamps a version built from their
contents. When anything changes, the version changes, and tablets that open
the site while online download the new set in the background.
"""
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "tools", ".github"}
KEEP_EXT = {".html", ".mp3", ".png", ".jpg", ".svg", ".json", ".css", ".js", ".webmanifest"}
SKIP_FILES = {"sw.js"}


def site_files():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            if name in SKIP_FILES or os.path.splitext(name)[1].lower() not in KEEP_EXT:
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/")
            out.append(rel)
    return out


def main():
    files = site_files()
    h = hashlib.sha256()
    for rel in files:
        h.update(rel.encode())
        with open(os.path.join(ROOT, rel), "rb") as f:
            h.update(f.read())
    version = h.hexdigest()[:12]

    # Folder URLs ("word-castle/") are what the menu links to, so cache those too.
    urls = ["./"]
    for rel in files:
        if rel.endswith("/index.html"):
            urls.append(rel[: -len("index.html")])
        elif rel == "index.html":
            continue
        urls.append(rel)

    with open(os.path.join(ROOT, "tools", "sw_template.js"), encoding="utf-8") as f:
        template = f.read()
    sw = template.replace("__VERSION__", version).replace("__FILES__", json.dumps(urls, indent=1))
    with open(os.path.join(ROOT, "sw.js"), "w", encoding="utf-8") as f:
        f.write(sw)
    print(f"sw.js written: version {version}, {len(urls)} files")


if __name__ == "__main__":
    main()
