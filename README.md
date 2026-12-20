# Kurdish Discourse on Translation

An edition in progress: Kurdish writing **about** translation — in journals, prefaces
and manuals, from the 1940s onward — given in the original, in English translation,
and with a commentary that places it.

Translations, transliterations, glosses and commentary by **Harem Abdalla Majeed**
([ORCID 0009-0004-3205-1440](https://orcid.org/0009-0004-3205-1440)), Translation
Studies, Kent State University.

A static site. No build step, no dependencies, no framework. Open `index.html` in a
browser and it works.

## Texts

| Year | Text | Author | Source |
|---|---|---|---|
| 1939 | گەلاوێژم چۆن ئەوێ؟ · *How Do I Want My Gelawêj?* | «ع.» | *Gelawêj*, Yr 1, No. 3, pp. 1–8 |
| 1939 | لە ژینەوە بۆ گەلاوێژ · *From Jîn to Gelawêj* | Piremerd | *Gelawêj*, Yr 1, No. 3, pp. 49–51 |
| 1940 | گەلاوێژم چۆن و بۆچی ئەوێ؟ · *How and Why Do I Want My Gelawêj?* | «ر. ن.» | *Gelawêj*, Yr 1, No. 4, pp. 1–5 |
| c.1943 | عومەر خەییام · *Omar Khayyam* (excerpt) | Dildar | *Gelawêj*, Yr 4, No. 1, pp. 34–38 |
| 1944 | شێوەی وەرگێڕان · *The Manner of Translation* | Tahir Arif | *Gelawêj*, Yr 5, No. 7, pp. 20–22 |
| 1944 | نووسین و تەرجەمە · *Writing and Translation* | Namî Abbasi | *Gelawêj*, Yr 5, No. 7, pp. 57–61 |
| 1939–48 | ئاگاداری و تکای ئیدارە · *The Editors' Notices on Translation* | the editors | *Gelawêj*, Yrs 1–6 |
| 1958 | وەرگێڕان هونەرە · *Translation Is an Art* — **a book** | Jemal Nebez | Jîn Press, Sulaimani |

The first seven are from *Gelawêj* (Baghdad, 1939–1949), and they are in conversation:

- **Yr 1, No. 3** carries both «ع.»'s complaint and Piremerd's article; No. 4 carries the reply.
- **Yr 5, No. 7** carries both Arif and Abbasi, who share the term *ḥarfī*.
- Piremerd (1939), Arif (1944) and Abbasi (1944) independently name **literal translation**
  as the thing damaging Kurdish prose.
- The editors' notices show the journal demanding source attribution in Years 1, 4, 5 and 6 —
  which is how we know Abbasi was describing a standing condition, not one lapse.

Nebez's 1958 booklet, written ten years after the journal closed, rules on the questions the
others left open — and, uniquely, **names its sources**: Safa Khulusi's Arabic manual *Fann
al-tarjama fī ḍawʾ al-dirāsāt al-muqārana* (Baghdad, 1956, published with Iraqi Ministry of
Education support) and Tytler's *Essay on the Principles of Translation* (1791). That is the
documented bridge from the Arabic manual tradition into Kurdish translation thought.

## Layout

```
index.html                 landing page: series intro, list of texts, editorial method
assets/style.css           the only stylesheet — edit here, not in the pages
texts/
  1944-arif-shewey-wergerran/
    index.html             the edition
    meta.json              metadata for the landing-page list
    source-ckb.txt         Kurdish source, plain text
    translation-en.md      English translation, plain text
  _template/               copy this to start a new text
tools/build_index.py       optional: regenerates the landing-page list from meta.json
```

Folder names begin with the year so they sort chronologically, and are skipped by the
build script if they start with `_`.

## Adding a text

See [`ADDING-A-TEXT.md`](ADDING-A-TEXT.md). Short version: copy `texts/_template/` to
`texts/<year>-<author>-<slug>/`, fill it in, run `python tools/build_index.py`.

## Editorial principles

Four, and they are the point of the series:

1. **Parallel text, numbered.** Source and translation side by side, paragraph by paragraph, so a passage can be cited.
2. **Examples stay in the text.** The author's examples are given where the author put them, in the parallel text, with transliterations and glosses beside them — not lifted into a separate display section, which only duplicates the text. Errors in the original are marked `[sic]` and discussed in the commentary, not silently repaired.
3. **Commentary: the text on its own terms first, lineage second.** Claims about where a scheme comes from are made only where there is evidence. Open questions stay open; no source is named on the strength of family resemblance.
4. **Corrections recorded, not made silently.** A table of what an earlier reading had, what it now reads, and why. Real ambiguities in the source are flagged as ambiguities.

## Source texts and quotation

Kurdish source texts here are **normalised reading editions** in modern orthography
(ڵ ڕ ێ ۆ). The original printings mostly used none of it. Fine for reading and
searching, not for quotation — quote from the scan.

## Citation

Each text's page carries citations in Chicago, MLA and APA — separately for the
translation and for the commentary, because they are separable contributions. GitHub
also reads `CITATION.cff`, so the repository's **Cite this repository** button works.

The series as a whole:

> Majeed, Harem Abdalla, editor and translator. *Kurdish Discourse on Translation*.
> 2026, hawrem.github.io/kurdish_translation/.

Passages are cited by the editorial paragraph numbers in the parallel text
(e.g. "Arif 1944, ¶13"), not by page — the original page breaks are not marked.

## Rights

<a name="rights"></a>

**Source texts.** A work published in Iraq before 1 January 1954 is in the public domain
if its author died before 1 January 1979. Each text's page records what is known about
its author's dates, and says so plainly when that is nothing. Check before publishing a
text anywhere beyond this repository.

**Editorial material.** The English translations, transliterations, glosses, commentary
and translation notes are © Harem Abdalla Majeed. **No reuse licence has been applied
yet** — deliberately. Applying one is easy to do and impossible to undo for a version
already released, and some journals treat a prior open licence as a complication at
submission. Decide once the publication route for these texts is settled.

## Status

Everything is a working draft until marked otherwise.

## Related

Companion to the [Gelawêj corpus](https://github.com/hawrem/Galawezh).
