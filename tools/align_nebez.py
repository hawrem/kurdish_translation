#!/usr/bin/env python3
"""Align the recovered Kurdish of Wergêran Hunere to the English translation.

Specific to this text, and kept for reproducibility rather than reuse.

Segmentation. pdftotext -layout right-aligns the RTL column, so the last line
of a paragraph is padded on the left. A leading run of 15 spaces or more marks
a paragraph end; page numbers are dropped. That yields 128 Kurdish paragraphs.

Alignment. A Gale-Church style dynamic program over character lengths, with a
bonus for shared anchors (years, and Latin words such as the URLs and "April"),
allowing merges up to 4:1 and 1:3 and unpaired blocks on either side. It is
reliable on the body prose and wrong on the title page, where the lines are too
short for length to carry information; the title page is corrected by hand in
`groups` below, and KU3 is split at "چاپی یەکەم" so the edition labels attach
to the right editions.

The result is a group alignment, not a paragraph alignment. 1958 Kurdish
printing runs to long paragraphs and the English divides some of them, so one
Kurdish paragraph can stand opposite five English ones; the pairing is honest
about that rather than splitting the Kurdish to match.
"""
import json, pathlib, re, html
KU=[x for x in pathlib.Path("/home/claude/ku_paras.txt").read_text(encoding="utf-8").split("\n") if x.strip()]
EN=[x for x in pathlib.Path("/home/claude/en_paras.txt").read_text(encoding="utf-8").split("\n") if x.strip()]
# --- hand correction: the title page, where length-based alignment cannot work ---
i=KU[2].find("چاپی یەکەم")
KU=KU[:2]+[KU[2][:i].strip(), KU[2][i:].strip()]+KU[3:]          # split KU3
groups=[([],[0]),([],[1]),([],[2]),          # his header, translator's note, his heading
        ([0],[3,4]),([1],[5]),([2],[6]),([3,4,5],[7]),
        ([6,7,8],[8]),([9,10,11],[9]),([12,13,14,15],[10]),([16],[])]
used_ku, used_en = 17, 11
path=json.load(open("/home/claude/align.json"))
for pi,di,pj,dj in path:
    if pj+dj<=used_en: continue
    k=[x+1 for x in range(pi,pi+di) if x+1>=used_ku]            # +1: KU3 was split
    e=[x for x in range(pj,pj+dj) if x>=used_en]
    if not k and not e: continue
    if not k:                                                   # English with no Kurdish
        if len(" ".join(EN[x] for x in e))<60: groups.append(([],e))   # his heading
        else: groups[-1]=(groups[-1][0], groups[-1][1]+e)              # continuation
        continue
    groups.append((k,e))
# fold any group that ended up with no English into the one before it
out=[]
for k,e in groups:
    if not e and out: out[-1]=(out[-1][0]+k, out[-1][1])
    else: out.append((k,e))
groups=out
print(f"groups={len(groups)}  KU covered={sum(len(k) for k,_ in groups)}/{len(KU)}  "
      f"EN covered={sum(len(e) for _,e in groups)}/{len(EN)}")
seenk=[x for k,_ in groups for x in k]; seene=[x for _,e in groups for x in e]
assert seenk==sorted(seenk) and seene==sorted(seene), "alignment not monotonic"
assert len(set(seenk))==len(seenk) and len(set(seene))==len(seene), "duplicate use"
miss_k=[i for i in range(len(KU)) if i not in set(seenk)]
miss_e=[i for i in range(len(EN)) if i not in set(seene)]
print("unpaired KU:",[i+1 for i in miss_k]," unpaired EN:",[i+1 for i in miss_e])
json.dump([[k,e] for k,e in groups], open("/home/claude/groups.json","w"))
print()
for n,(k,e) in enumerate(groups[:12],1):
    print(f"{n:3d}  KU{[x+1 for x in k]} -> EN{[x+1 for x in e]}")
    print(f"      {' '.join(KU[x] for x in k)[:62]}")
    print(f"      {' '.join(EN[x] for x in e)[:62]}")

# --- page generation ---
import json, pathlib, re, html
ROOT=pathlib.Path("/home/claude/kurdish-discourse-on-translation")
P=ROOT/"texts/1958-nebez-wergeran-hunere/index.html"
KU=[x for x in pathlib.Path("/home/claude/ku_paras.txt").read_text(encoding="utf-8").split("\n") if x.strip()]
i=KU[2].find("چاپی یەکەم"); KU=KU[:2]+[KU[2][:i].strip(),KU[2][i:].strip()]+KU[3:]
s=P.read_text(encoding="utf-8")
EN=[html.unescape(x).strip() for x in re.findall(r'<div class="en">(.*?)</div>', s, re.S)]
groups=json.load(open("/home/claude/groups.json"))

def cell(items, src, cls):
    if not items: return f'<div class="{cls}"></div>'
    if len(items)==1: return f'<div class="{cls}">{src[items[0]]}</div>'
    inner="".join(f"<p>{src[x]}</p>" for x in items)
    return f'<div class="{cls}">{inner}</div>'

rows=['  <div class="colhead">',
      '    <span>¶</span><span>Sorani Kurdish (source)</span><span>English</span>',
      '  </div>','']
n=0
for k,e in groups:
    n+=1
    rub=" rubric" if not k and len(" ".join(EN[x] for x in e))<60 else ""
    rows.append(f'  <div class="para{rub}">')
    rows.append(f'    <div class="num">{n}</div>')
    rows.append("    "+cell(k,KU,"ku"))
    rows.append("    "+cell(e,EN,"en"))
    rows.append("  </div>")
    rows.append("")
block="\n".join(rows).rstrip()+"\n"

caution='''  <div class="caution">
    <strong>On the parallel text</strong>
    The Kurdish is recovered from the 2008 electronic fourth edition, whose embedded font has a
    broken character map; <code>tools/clean_nebez_pdf.py</code> documents the recovery and
    <code>source-ckb.txt</code> holds its output. Two residues remain: the PDF does not
    distinguish the vowel ە from the consonant ه, which were separated by lexicon lookup, and
    about thirty bracket pairs are still mirrored. Quote the Kurdish from the PDF, not from here.
    The pairing is by group, not by paragraph: 1958 Kurdish printing runs to long paragraphs, and
    the English below divides some of them for readability, so a single Kurdish paragraph may
    stand opposite several English ones. Rows with no Kurdish are headings supplied by the
    translator.
  </div>'''

a=s.index('  <div class="caution">'); b=s.index('</div>', s.index('Read and quote', a) if 'Read and quote' in s[a:a+1200] else a)+len('</div>')
a2=s.index('  <div class="solo'); b2=s.rindex('</div>', 0, s.index('</section>', a2))+len('</div>')
s=s[:a2]+block+s[b2+1:]
a=s.index('  <div class="caution">'); b=s.index('</div>\n', a)+len('</div>\n')
s=s[:a]+caution+"\n"+s[b:]
P.write_text(s,encoding="utf-8")

css=ROOT/"assets/style.css"; c=css.read_text(encoding="utf-8")
if ".para.rubric" not in c:
    c+='''
/* ---------- headings supplied by the translator, inside the parallel grid ---------- */
.para.rubric .en{font-size:1.1rem; font-weight:600; color:var(--accent)}
.para .ku p,.para .en p{margin:0 0 .7rem}
.para .ku p:last-child,.para .en p:last-child{margin-bottom:0}
'''
    css.write_text(c,encoding="utf-8")
print("para blocks:", s.count('<div class="para'), "| solo left:", s.count('class="solo'))
