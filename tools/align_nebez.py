#!/usr/bin/env python3
"""Segment the recovered Kurdish of Wergêran Hunere and align it to the English.

Specific to this text, and kept so the pairing can be checked and redone.

Segmentation. pdftotext -layout right-aligns the RTL column, so the last line
of a paragraph is left-padded. A leading run of 5 spaces or more marks a
paragraph end; page numbers are dropped. A short line ending in a colon is a
label for what follows ("چاپی دووەم:", "سەرنج:"), so it is joined forward
before alignment, or the length model attaches it to the paragraph above and
every edition label lands one row early.

Alignment. A Gale-Church style dynamic program over character lengths with a
bonus for shared anchors (years, Latin words), allowing merges and unpaired
blocks on either side. Where the English divides one long Kurdish paragraph,
the Kurdish is divided with it at the nearest sentence boundary, so the rows
stay one-to-one; the division follows the translator's, it is not independent.
Four lines that the length model puts on the wrong side of a break are moved
by name in FWD and BACK, and three English headings that have no Kurdish at
all are listed in ADDED.

Result: 114 rows, 86 of them one-to-one. The rest are title-page lines and
two-line headings that answer to a single English sentence, plus the three
translator's headings.
"""
import json, re
exec(open("/home/claude/seg.py").read().split("print(f\"{'th'")[0])
KU=seg(5)
merged=[]; i=0
while i<len(KU):
    k=KU[i]
    if len(k)<46 and k.rstrip().endswith((":","\u061B")) and i+1<len(KU):
        merged.append(k.rstrip()+" "+KU[i+1]); i+=2
    else: merged.append(k); i+=1
KU=merged
p=align(KU)
SENT=re.compile(r"(?<=[.؟!:])\s+")
def split_ku(k,t):
    s=[x for x in SENT.split(k) if x.strip()]; n=len(t)
    if len(s)<n: return None
    tot=sum(t); want=[sum(t[:i+1])/tot for i in range(n-1)]
    cum=[];run=0
    for x in s: run+=len(x)+1; cum.append(run/(len(k)+1))
    cuts=[min(range(len(s)-1),key=lambda i:abs(cum[i]-w))+1 for w in want]
    if len(set(cuts))<n-1 or any(cuts[i]>=cuts[i+1] for i in range(len(cuts)-1)): return None
    out=[];prev=0
    for c in cuts+[len(s)]: out.append(" ".join(s[prev:c])); prev=c
    return out if all(x.strip() for x in out) else None
ADDED={"To the reader","The author's note on sources","Title page and printing history"}
HEAD=lambda s: s.strip() in ADDED   # headings the translator supplied, with no Kurdish
rows=[]
for pi,di,pj,dj in p:
    k=KU[pi:pi+di]; e=[EN[x] for x in range(pj,pj+dj)]
    if not k: rows.append(([],e)); continue
    if not e:
        if rows: rows[-1]=(rows[-1][0]+k, rows[-1][1])
        continue
    if dj>1:                                   # peel the translator's own headings off
        body=[x for x in e if not HEAD(x)]; heads=[(i,x) for i,x in enumerate(e) if HEAD(x)]
        if heads and body:
            if len(body)>1:
                parts=split_ku(" ".join(k),[len(x) for x in body])
                new=[([a],[b]) for a,b in zip(parts,body)] if parts else [(k,body)]
            else: new=[(k,body)]
            for i,h in heads:
                (rows.append(([],[h])) if i>=len(e)-1 else new.insert(0,([],[h])))
            rows.extend(new); continue
        parts=split_ku(" ".join(k),[len(x) for x in e])
        if parts: rows.extend(([a],[b]) for a,b in zip(parts,e)); continue
    rows.append((k,e))
# one-time repositioning of lines the length model puts on the wrong side
FWD=["بەندی یەکەم","کورد و وەرگێڕان","بەسرە"]; BACK={"چاپی دووەم"}
FWD_PREFIX=("وەک لە سەرەتای نامیلکەکەدا",)
moves=[]
for n,(k,e) in enumerate(rows):
    for t in [x for x in k if x.strip() in FWD or x.strip().startswith(FWD_PREFIX)]:
        k.remove(t); moves.append((n+1,t,0))
    for t in [x for x in k if x.strip() in BACK]:
        k.remove(t); moves.append((n-1,t,1))
for target,t,tail in moves:                      # apply once; keep original order
    if 0<=target<len(rows):
        rows[target][0].append(t) if tail else rows[target][0].insert(0,t)
for k,e in rows:                                 # restore document order within a row
    if len(k)>1 and any(x.strip() in FWD for x in k):
        k.sort(key=lambda x: FWD.index(x.strip()) if x.strip() in FWD else len(FWD))
rows=[(k,e) for k,e in rows if k or e]
one=sum(1 for k,e in rows if len(k)==1 and len(e)==1)
print(f"rows={len(rows)}  1:1={one}  >1EN={sum(1 for k,e in rows if len(e)>1)}  "
      f">1KU={sum(1 for k,e in rows if len(k)>1)}  KUonly={sum(1 for k,e in rows if not e)}")
json.dump([[k,e] for k,e in rows],open("/home/claude/rows.json","w"))
for n,(k,e) in enumerate(rows,1):
    if len(k)>1 or len(e)>1 or not k or not e:
        print(f"{n:3d} [{len(k)}:{len(e)}] {(' // '.join(k)[:48] if k else '—'):50s} | {(' // '.join(e)[:52] if e else '—')}")

# --- page generation ---
import json, pathlib, re, html
ROOT=pathlib.Path("/home/claude/kurdish-discourse-on-translation")
P=ROOT/"texts/1958-nebez-wergeran-hunere/index.html"
rows=json.load(open("/home/claude/rows.json"))
s=P.read_text(encoding="utf-8")
def cell(items,cls):
    if not items: return f'<div class="{cls}"></div>'
    if len(items)==1: return f'<div class="{cls}">{items[0]}</div>'
    return f'<div class="{cls}">'+"".join(f"<p>{x}</p>" for x in items)+"</div>"
ADDED={"To the reader","The author's note on sources","Title page and printing history"}
out=['  <div class="colhead">',
     '    <span>¶</span><span>Sorani Kurdish (source)</span><span>English</span>',
     '  </div>','']
for n,(k,e) in enumerate(rows,1):
    rub=" rubric" if (not k and e and e[0].strip() in ADDED) else ""
    out+=[f'  <div class="para{rub}">', f'    <div class="num">{n}</div>',
          "    "+cell(k,"ku"), "    "+cell(e,"en"), "  </div>", ""]
block="\n".join(out).rstrip()+"\n"
END="</section>\n\n<section id=\"commentary\">"
a=s.index('  <div class="colhead">'); b=s.index(END,a)
assert a<b, "splice bounds"
s=s[:a]+block+s[b:]
caution='''  <div class="caution">
    <strong>On the parallel text</strong>
    The Kurdish is recovered from the 2008 electronic fourth edition, whose embedded font has a
    broken character map; <code>tools/clean_nebez_pdf.py</code> documents the recovery and
    <code>source-ckb.txt</code> holds its output. Two residues remain: the PDF does not
    distinguish the vowel ە from the consonant ه, which were separated by lexicon lookup, and
    about thirty bracket pairs are still mirrored. Quote the Kurdish from the PDF, not from here.
    Paragraph division follows the 1958 printing, recovered from the line breaks of the
    right-aligned column. Where the English divides one long Kurdish paragraph, the Kurdish is
    divided with it at the same sentence boundary; where several short lines of the title page or
    a two-line heading answer to one English sentence, they share a row. Three rows carry no
    Kurdish: they are headings supplied by the translator.
  </div>'''
a=s.index('  <div class="caution">'); b=s.index('</div>\n',a)+len('</div>\n')
s=s[:a]+caution+"\n"+s[b:]
P.write_text(s,encoding="utf-8")
print("para rows:",s.count('<div class="para'))
