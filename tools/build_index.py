#!/usr/bin/env python3
"""Regenerate the list of texts on the landing page.

Reads texts/<slug>/meta.json for every text folder and rewrites the block
between the TEXT LIST START / TEXT LIST END markers in index.html.

Optional. The site works without ever running this — the generated list is
committed. Run it when you add a text and would rather not hand-edit the list.

    python tools/build_index.py

Folders beginning with "_" are skipped, so texts/_template/ is ignored.
"""

import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
TEXTS = ROOT / "texts"
START = "<!-- TEXT LIST START -->"
END = "<!-- TEXT LIST END -->"

REQUIRED = ("year", "title_ku", "title_en", "author", "source")


def load():
    entries = []
    for folder in sorted(TEXTS.iterdir()):
        if not folder.is_dir() or folder.name.startswith("_"):
            continue
        meta_path = folder / "meta.json"
        if not meta_path.exists():
            print(f"  ! {folder.name}: no meta.json, skipped", file=sys.stderr)
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        missing = [k for k in REQUIRED if not meta.get(k)]
        if missing:
            print(f"  ! {folder.name}: missing {', '.join(missing)}", file=sys.stderr)
            continue
        meta["slug"] = folder.name
        entries.append(meta)
    entries.sort(key=lambda m: (m.get("order", 0), m["slug"]))
    return entries


def render(entries):
    out = [START, "  <ul class=\"texts\">", ""]
    for m in entries:
        status = (m.get("status") or "").strip().lower()
        tag = ""
        if status == "draft":
            tag = '<span class="tag draft">Draft</span>'
        elif status:
            tag = f'<span class="tag">{html.escape(status.title())}</span>'
        note = m.get("note", "").strip()
        note_html = f'\n          <span class="t-note">{note}</span>' if note else ""
        out.append(f"""    <li>
      <a class="entry" href="texts/{m['slug']}/">
        <span class="year">{html.escape(m['year'])}</span>
        <span>
          <span class="t-ku">{m['title_ku']}</span>
          <span class="t-en">{html.escape(m['title_en'])}</span>{tag}
          <span class="t-meta">{html.escape(m['author'])} · {m['source']}</span>{note_html}
        </span>
      </a>
    </li>
""")
    out += ["  </ul>", f"  {END}"]
    return "\n".join(out)


def main():
    entries = load()
    if not entries:
        sys.exit("No texts with a valid meta.json found — nothing written.")

    page = INDEX.read_text(encoding="utf-8")
    if START not in page or END not in page:
        sys.exit(f"Markers not found in {INDEX.name}. Expected {START} and {END}.")

    head, rest = page.split(START, 1)
    _, tail = rest.split(END, 1)
    INDEX.write_text(head + render(entries) + tail, encoding="utf-8")

    print(f"Wrote {len(entries)} text(s) into {INDEX.name}:")
    for m in entries:
        print(f"  {m['year']}  {m['title_en']}  ({m['slug']})")


if __name__ == "__main__":
    main()
