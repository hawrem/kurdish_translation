#!/usr/bin/env python3
"""Recover readable Sorani Kurdish from the 2008 Wergêran Hunere PDF.

The PDF's embedded font has a broken ToUnicode CMap. Text extracted from it
with pdftotext comes out in three damaged layers:

  1. Most letters are Arabic *presentation forms* (U+FB50-FDFF, U+FE70-FEFF)
     rather than base letters, so ب, گ, ل and others appear to be missing.
     NFKC normalisation recovers them.

  2. The Kurdish-specific letters ێ, ڵ, ڕ and the ligature ڵا have no usable
     presentation forms, so the font maps them into the Private Use Area.
     The mapping, worked out from context, is:

         U+E001 -> ڕ
         U+E004 -> ێ        (final form)
         U+E005 -> ێ        (medial form)
         U+E006 -> ێ        (initial form)
         U+E002 -> ڵا       (ligature)
         U+E003 -> ڵا       (ligature)
         U+E008 -> ڵ
         U+E009 -> ڵ

  3. Those PUA runs sit inside LRE...PDF bidi embeddings (U+202A ... U+202C),
     where the characters are stored in visual order. Inside an RTL line that
     reverses them, so each embedding's content has to be reversed before the
     marks are stripped. Without this, وەرگێڕان comes out as وەرگڕێان.
     Embeddings holding digits or Latin text are the exception: those are
     already in logical order and are left alone. Digit runs outside any
     embedding are mirrored and are reversed, with their brackets, so that
     the dates read correctly (٨٥٦٢ -> ٢٦٥٨, lirpA -> April).

The Kurdish vowel ە is not distinguished from the consonant ه in the output:
both arrive as HEH. U+FEEA (HEH FINAL FORM) is always the vowel ە, because
only the vowel takes a final form. A bare U+0647 is the consonant ه when it
begins a word, and otherwise ambiguous: after a letter that joins only to the
right it may be either the isolated vowel (وردە) or a word-internal consonant
(بەرهەم). Each ambiguous position is decided by a Sorani lexicon, scoring the
candidate readings of the whole word and falling back to the vowel, which is
the commoner case. The sequence ەە is impossible in Sorani orthography and is
used as a check on the result.

One further repair is made, and only where the lexicon confirms it: ر -> ڕ.
Restoring lost word spaces was tried and abandoned; too many Kurdish words
split into two shorter dictionary words (نووسینی -> نوو + سینی) for it to be
safe without a frequency model.

Usage:
    python tools/clean_nebez_pdf.py INPUT.pdf OUTPUT.txt [--lexicon ckb.dic]

Requires pdftotext (poppler-utils). The lexicon is optional; without it the
decoding still runs and only the lexicon-confirmed repairs are skipped.
"""

import argparse
import collections
import pathlib
import re
import subprocess
import sys
import unicodedata as ud

PUA = {
    "\ue001": "\u0695",        # ڕ
    "\ue004": "\u06CE",        # ێ  final
    "\ue005": "\u06CE",        # ێ  medial
    "\ue006": "\u06CE",        # ێ  initial
    "\ue002": "\u06B5\u0627",  # ڵا ligature
    "\ue003": "\u06B5\u0627",  # ڵا ligature
    "\ue008": "\u06B5",        # ڵ
    "\ue009": "\u06B5",        # ڵ
}

# letters that join only to the right, so the next letter stands isolated
NONCONN = set("\u0627\u0623\u0622\u0625\u062F\u0630\u0631\u0695"
              "\u0632\u0698\u0648\u06C6\u06C7\u06D5\u0624")

ARABIC = re.compile(r"[\u0600-\u06FF]+")
LTR = re.compile(r"[0-9\u0660-\u0669A-Za-z]"
                 r"(?:[0-9\u0660-\u0669A-Za-z ()\[\]/.:\u2013\u2014-]*"
                 r"[0-9\u0660-\u0669A-Za-z])?")
HAS_LTR = re.compile(r"[0-9\u0660-\u0669A-Za-z]")
MIRROR = str.maketrans("()[]{}<>", ")(][}{><")
KEEP_OPEN, KEEP_CLOSE = "\x01", "\x02"   # marks a run already in logical order
MARKS = set(range(0x202A, 0x202F)) | {0x200B, 0x200C, 0x200D, 0x200E, 0x200F}


def extract(pdf):
    try:
        return subprocess.run(["pdftotext", str(pdf), "-"],
                              capture_output=True, text=True,
                              check=True, timeout=300).stdout
    except FileNotFoundError:
        sys.exit("pdftotext not found. Install poppler-utils.")


def decode(raw):
    """Resolve bidi embeddings, map the PUA, normalise presentation forms."""
    out, i = [], 0
    while i < len(raw):
        ch = raw[i]
        if ch == "\u202a":                       # LRE: content is visual order
            j = raw.find("\u202c", i + 1)
            if j == -1:
                j = len(raw)
            span = [c for c in raw[i + 1:j] if ord(c) not in MARKS]
            if HAS_LTR.search("".join(span)):
                # digits and Latin inside an embedding are already logical
                out.append(KEEP_OPEN)
                out.extend(span)
                out.append(KEEP_CLOSE)
            else:
                out.extend(reversed(span))
            i = j + 1
            continue
        if ord(ch) in MARKS:
            i += 1
            continue
        out.append(ch)
        i += 1

    res = []
    for ch in out:
        if ch in PUA:
            res.append(PUA[ch])
        elif ch == "\uFEEA":                     # HEH FINAL FORM is always ە
            res.append("\u06D5")
        else:
            res.append(ud.normalize("NFKC", ch))
    return "".join(res)


def fix_ltr_runs(text):
    """Reverse mirrored digit/Latin runs, except those already logical."""
    parts, i = [], 0
    while i < len(text):
        a = text.find(KEEP_OPEN, i)
        if a == -1:
            parts.append(LTR.sub(
                lambda m: m.group(0)[::-1].translate(MIRROR), text[i:]))
            break
        parts.append(LTR.sub(
            lambda m: m.group(0)[::-1].translate(MIRROR), text[i:a]))
        b = text.find(KEEP_CLOSE, a)
        if b == -1:
            parts.append(text[a + 1:])
            break
        parts.append(text[a + 1:b])
        i = b + 1
    return "".join(parts)


def _score(word, lex):
    """1000 if the whole form is known, else the length of its longest
    known prefix of 3 or more letters, else 0."""
    if word in lex:
        return 1000
    for n in range(len(word), 2, -1):
        if word[:n] in lex:
            return n
    return 0


def fix_heh(text, lex=None):
    """Decide each bare HEH between the vowel ە and the consonant ه.

    Word-initial HEH is the consonant. Elsewhere, HEH after a letter that
    joins only to the right is ambiguous; the lexicon decides, and where it
    cannot, the vowel wins. ەە never occurs in Sorani, so any candidate
    containing it is rejected outright.
    """
    lex = lex or set()

    def one(m):
        tok = m.group(0)
        pos = [k for k, c in enumerate(tok)
               if c == "\u0647" and k > 0 and tok[k - 1] in NONCONN]
        if not pos:
            return tok
        best, best_score = None, -1
        for mask in range(1 << len(pos)):
            cand = list(tok)
            for b, k in enumerate(pos):
                cand[k] = "\u06D5" if (mask >> b) & 1 else "\u0647"
            cand = "".join(cand)
            if "\u06D5\u06D5" in cand:
                continue
            # prefer the vowel on ties: it is much the commoner reading
            sc = _score(cand, lex) * 2 + bin(mask).count("1")
            if sc > best_score:
                best, best_score = cand, sc
        return best if best else tok

    return ARABIC.sub(one, text)
def load_lexicon(path):
    words = set()
    if not path or not pathlib.Path(path).exists():
        return words
    for line in pathlib.Path(path).read_text(encoding="utf-8",
                                             errors="replace").splitlines()[1:]:
        w = line.split("/")[0].strip()
        if w and ARABIC.fullmatch(w):
            words.add(w)
    return words


def repair(text, lex):
    """ر -> ڕ, where that makes a known word and the original is not one."""
    if not lex:
        return text, collections.Counter()
    counts = collections.Counter()

    def fix_token(tok):
        if len(tok) < 4 or tok in lex or "\u0631" not in tok:
            return tok
        hits = [tok[:i] + "\u0695" + tok[i + 1:]
                for i, c in enumerate(tok) if c == "\u0631"]
        hits = [h for h in hits if h in lex]
        if len(hits) == 1:
            counts["ر->ڕ"] += 1
            return hits[0]
        return tok

    return ARABIC.sub(lambda m: fix_token(m.group(0)), text), counts


def tidy(text):
    text = re.sub(r"[ \t]+", " ", text)
    # a mirrored bracket pair around a footnote marker or date: ") (٣٦ساڵ".
    # Arabic-Indic digits sit inside the Arabic block, so they are matched
    # explicitly rather than by excluding "Arabic".
    text = re.sub(r"\)([ \u2013\u2014-]*)\((\*?[\u0660-\u06690-9]+)"
                  r"(?![\u0660-\u06690-9])", r"(\2)\1", text)
    text = re.sub(r"\)[ ]*\(([A-Za-z][A-Za-z0-9 ]*?)"
                  r"(?=[\u0621-\u063A\u0641-\u064A\u066E-\u06FF])",
                  r"(\1) ", text)
    # parentheses enclosing Arabic are mirrored too: ")تألیف(" -> "(تألیف)"
    text = re.sub(r"\)([^()\n]*[\u0621-\u063A\u0641-\u064A\u066E-\u06FF]"
                  r"[^()\n]*)\(", r"(\1)", text)
    # space after Arabic punctuation, but never inside a Latin run or a URL
    text = re.sub(r" ?([،؛؟]) ?", r"\1 ", text)
    text = re.sub(r"(?<![A-Za-z0-9]) ?([.:]) ?(?![A-Za-z0-9])", r"\1 ", text)
    text = re.sub(r"(?<=[A-Za-z])\. (?=[A-Za-z])", ".", text)
    text = re.sub(r"« ?", "«", text)
    text = re.sub(r" ?»", "»", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def coverage(text, lex):
    toks = ARABIC.findall(text)
    if not lex or not toks:
        return None
    return sum(1 for t in toks if t in lex) / len(toks), len(toks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("out")
    ap.add_argument("--lexicon", default=None,
                    help="hunspell-style .dic of Sorani forms, one per line")
    a = ap.parse_args()

    lex = load_lexicon(a.lexicon)
    text = fix_heh(fix_ltr_runs(decode(extract(a.pdf))), lex)
    text, counts = repair(text, lex)
    text = tidy(text)
    pathlib.Path(a.out).write_text(text, encoding="utf-8")

    cov = coverage(text, lex)
    print(f"wrote {a.out}  ({len(text)} chars, {len(ARABIC.findall(text))} tokens)")
    print(f"  ێ {text.count(chr(0x06CE))}   ڵ {text.count(chr(0x06B5))}   "
          f"ڕ {text.count(chr(0x0695))}   ە {text.count(chr(0x06D5))}   "
          f"ه {text.count(chr(0x0647))}")
    if counts:
        print(f"  lexicon-confirmed repairs: {dict(counts)}")
    if cov:
        print(f"  lexicon coverage: {cov[0]:.1%} of {cov[1]} tokens")
    bad = text.count("\u06D5\u06D5")
    print(f"  illegal ەە sequences remaining: {bad}")


if __name__ == "__main__":
    main()
