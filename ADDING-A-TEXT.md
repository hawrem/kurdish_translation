# Adding a text

Five steps. Nothing to install beyond Python, and Python is only needed for step 4.

## 1. Make the folder

Copy `texts/_template/` to `texts/<year>-<author>-<slug>/`, lowercase, hyphens only:

```
texts/1958-nebez-wergeran-hunere/
texts/1947-sajadi-zimani-kurdi/
```

The year prefix keeps the folders in chronological order.

## 2. Drop in the plain texts

- `source-ckb.txt` — the Kurdish, one paragraph per line, no wrapping
- `translation-en.md` — the English

These are the working files. The HTML page is built from them by hand, and they stay
in the folder as the citable plain-text record.

## 3. Fill in `index.html`

The template has every section stubbed. Replace the ALL-CAPS placeholders, then:

**Parallel text.** One `<div class="para">` per paragraph. The three children are the
paragraph number, the Kurdish, the English:

```html
<div class="para">
  <div class="num">7</div>
  <div class="ku">KURDISH</div>
  <div class="en">ENGLISH</div>
</div>
```

Add `rubric` to the outer div for a numbered heading in the original:
`<div class="para rubric">`.

**Inline Kurdish or Arabic inside an English sentence** uses `ku-inline`:

```html
<span dir="rtl" class="ku-inline">وەرگێڕان</span>
```

**Examples in the source** stay in the parallel text where the author put them. Do not build
a separate section for them — giving each example its own card duplicates the text and reads as
apparatus. Put transliterations and glosses in the English column beside the example, and any
observation about an example in the commentary.

**A book rather than an article.** Where there is no clean parallel source — a long work, or a
source text that cannot be rendered faithfully — use `.solo` blocks instead of `.para` (one
number, one column), say in a `.caution` box at the top of the section why there is no parallel
column, say so in a `caution` box and keep the source text in the folder anyway, with a note
saying what is and is not reliable about it.

**Commentary.** The template's headings are a default, not a requirement — but keep
"the text on its own terms" before "where it comes from", and keep an open-question
section. If the lineage is unresolved, say that.

**Delete any section you do not need.** A text with no examples should not have an
empty examples section; remove it from the page and from the `<nav>`.

## 4. Fill in `meta.json` and rebuild the list

```json
{
  "year": "1958",
  "title_ku": "وەرگێڕان هونەرە",
  "title_en": "Translation is an Art",
  "author": "Jamal Nebez",
  "source": "<em>Publisher</em> (Place), pp. 1–120",
  "note": "One or two sentences on what it argues.",
  "status": "draft",
  "order": 1958
}
```

`status` is `draft`, anything else you want shown as a tag, or `""` for no tag.
`order` is the sort key — use the year, or a decimal like `1944.5` to place a text
between two others. `source` and the two titles may contain HTML; the rest is escaped.

Then:

```
python tools/build_index.py
```

It rewrites only the block between `<!-- TEXT LIST START -->` and
`<!-- TEXT LIST END -->` in `index.html`. Safe to run repeatedly. It skips folders
beginning with `_` and warns about any folder missing a valid `meta.json`.

If you would rather not run Python, hand-edit that block instead — the script is a
convenience, not a dependency.

## 5. Check and commit

Open `index.html` and the new text's page in a browser. Check:

- the Kurdish column is right-aligned and the English left-aligned
- inline Kurdish inside English sentences has not reversed the surrounding punctuation
- the new entry appears on the landing page and its link works

Then commit.

## A note on scope

Each page should be readable by someone who does not read Kurdish and has never heard
of the author. That is the test for the commentary: not whether it is complete, but
whether a reader coming in cold learns where the text sits and why it is worth their
time.

## How the Nebez parallel text was aligned

See `tools/clean_nebez_pdf.py` for the character recovery and `tools/align_nebez.py`
for the segmentation and alignment. The pairing is by group: one Kurdish paragraph
may stand opposite several English ones, because 1958 Kurdish printing runs to long
paragraphs and the English divides some of them for readability.
