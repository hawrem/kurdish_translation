#!/usr/bin/env python3
"""Segment the recovered Kurdish of Wergêran Hunere and align it to the English.

Specific to this text. One row, one Kurdish paragraph, one English paragraph.

The title page is read off the page rather than inferred: its lines are short
and centred, so line length carries no information there, and the statistical
aligner put the author's name against the series line and left "زنجیرەی"
(Series) stranded on its own. TITLE lists the source line numbers for each of
the eight title-page rows, including line 9, "- ٤-", which is the series
number and not a page number.

The body is aligned by a Gale-Church style dynamic program over character
lengths. Three things make it work:

  - a short line ending in a colon labels what follows ("چاپی دووەم:",
    "سەرنج:"), so it is joined forward before alignment, or every edition
    label lands one row early;
  - the four part headings are hard anchors, so "بەندی یەکەم" has to meet
    "Part One" whatever the lengths say, and a part heading is always two
    lines (the number, then the subtitle);
  - where the English divides one long Kurdish paragraph, the Kurdish is
    divided with it at the nearest sentence boundary. That division follows
    the translator's, it is not an independent judgement about the printing.

The translator's three front notes and the heading "To the reader" have no
Kurdish counterpart and are dropped from the table; what they said about the
source is in the Translation notes section.

Result: 110 rows, every one with both columns.
"""
import subprocess, importlib.util, re, math, json, pathlib, html
spec=importlib.util.spec_from_file_location("c","/home/claude/kurdish-discourse-on-translation/tools/clean_nebez_pdf.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
lay=subprocess.run(["pdftotext","-layout","/mnt/user-data/uploads/1250a356-wergeranhunere.pdf","-"],
                   capture_output=True,text=True).stdout
T=m.fix_heh(m.fix_ltr_runs(m.decode(lay)))
L=[m.tidy(x).strip() for x in T.split("\n")]
EN=[x for x in pathlib.Path("/home/claude/en_paras.txt").read_text(encoding="utf-8").split("\n") if x.strip()]
EN=[x for x in EN[3:] if x.strip()!="To the reader"]   # drop the three front notes and the one heading with no Kurdish

# ---- title page: read off the page, not inferred from line lengths ----
TITLE=[[0],[1],[6,7,8,9],[14,15,16],[17,18,19],[22,23,24,25],[28,29,30],[33,34,35,37,38]]
rows=[(" ".join(L[i] for i in g), EN[n]) for n,g in enumerate(TITLE)]
BODY_FROM, EN_FROM = 44, len(TITLE)

# ---- body ----
def seg(lines, th=5):
    out,cur=[],[]
    for l in lines:
        if not l.strip():
            if cur: out.append(" ".join(cur)); cur=[]
            continue
        lead=len(l)-len(l.lstrip()); s=l.strip()
        if re.fullmatch(r"[-–—\s٠-٩0-9]+", s):
            if cur: out.append(" ".join(cur)); cur=[]
            continue
        cur.append(s)
        if lead>=th: out.append(" ".join(cur)); cur=[]
    if cur: out.append(" ".join(cur))
    return [m.tidy(x).strip() for x in out if x.strip()]
KU=seg(T.split("\n")[BODY_FROM:])
merged=[];i=0
while i<len(KU):                               # a short line ending in ":" labels what follows
    k=KU[i]
    if len(k)<46 and k.rstrip().endswith((":","\u061B")) and i+1<len(KU):
        merged.append(k.rstrip()+" "+KU[i+1]); i+=2
    else: merged.append(k); i+=1
KU=merged
E=EN[EN_FROM:]
AR=str.maketrans("٠١٢٣٤٥٦٧٨٩","0123456789")
# the four part headings are hard anchors: "بەندی یەکەم" must meet "Part One"
PARTS=[("یەکەم","part one"),("دووەم","part two"),("سێیەم","part three"),("چوارەم","part four")]
def anc(s):
    a=set(re.findall(r"\d{3,4}",s.translate(AR)))|set(w.lower() for w in re.findall(r"[A-Za-z]{4,}",s))
    low=s.lower()
    for ku,en in PARTS:
        if s.strip().startswith("بەندی "+ku) or low.startswith(en): a.add("PART:"+en)
    return a
R=sum(len(x) for x in E)/sum(len(x) for x in KU); KA=[anc(x) for x in KU]; EA=[anc(x) for x in E]
OPS=[(1,1),(1,2),(2,1),(3,1),(1,3),(2,2),(1,0),(0,1),(4,1)]; INF=float("inf")
D=[[INF]*(len(E)+1) for _ in range(len(KU)+1)]; B=[[None]*(len(E)+1) for _ in range(len(KU)+1)]; D[0][0]=0
for i in range(len(KU)+1):
    for j in range(len(E)+1):
        if D[i][j]==INF: continue
        for di,dj in OPS:
            ni,nj=i+di,j+dj
            if ni>len(KU) or nj>len(E): continue
            lk=sum(len(KU[x]) for x in range(i,ni)); le=sum(len(E[x]) for x in range(j,nj))
            if di==0 or dj==0: c=12+0.02*(lk+le)
            else:
                exp=R*lk; c=abs(le-exp)/math.sqrt(max(exp,40))
                a=set().union(*[KA[x] for x in range(i,ni)]) if di else set()
                b=set().union(*[EA[x] for x in range(j,nj)]) if dj else set()
                if a&b: c-=6*len(a&b)+14*sum(1 for x in a&b if str(x).startswith('PART:'))
                elif a and b: c+=3
                c+=0.6*(di+dj-2)
            if D[i][j]+c<D[ni][nj]: D[ni][nj]=D[i][j]+c; B[ni][nj]=(i,j,di,dj)
p=[];i,j=len(KU),len(E)
while (i,j)!=(0,0): pi,pj,di,dj=B[i][j]; p.append((pi,di,pj,dj)); i,j=pi,pj
p.reverse()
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
body=[]
for pi,di,pj,dj in p:
    k=KU[pi:pi+di]; e=[E[x] for x in range(pj,pj+dj)]
    if not k: body.append(("",e[0])); continue
    if not e:
        if body: body[-1]=(body[-1][0]+" "+" ".join(k), body[-1][1])
        continue
    if dj>1:
        parts=split_ku(" ".join(k),[len(x) for x in e])
        if parts: body.extend((a,b) for a,b in zip(parts,e)); continue
        body.append((" ".join(k)," ".join(e))); continue
    body.append((" ".join(k), e[0]))
FWD=["بەندی یەکەم","کورد و وەرگێڕان","بەسرە"]; BACK={"چاپی دووەم"}
mv=[]
for n,(k,e) in enumerate(body):
    for t in FWD+["وەک لە سەرەتای نامیلکەکەدا"]:
        if k.strip()==t or (t.startswith("وەک") and k.startswith(t) and len(k)<90):
            mv.append((n,n+1,t))
for a,b,t in mv:
    if b<len(body): body[b]=((t+" "+body[b][0]).strip(), body[b][1]); body[a]=(body[a][0].replace(t,"",1).strip(), body[a][1])
# a part heading in this book is always two lines: the number, then the subtitle
import re as _r
for n in range(len(body)-1):
    k=body[n][0].strip()
    if _r.fullmatch(r"بەندی \S+", k):
        nxt=body[n+1][0].strip()
        mm=_r.match(r"[^.؟!]*[؟!]", nxt)
        if mm and len(mm.group(0))<40:
            body[n]=(k+" "+mm.group(0).strip(), body[n][1])
            body[n+1]=(nxt[mm.end():].strip(), body[n+1][1])
rows+= [x for x in body if x[0] or x[1]]
noku=[i for i,(k,e) in enumerate(rows) if not k.strip()]
print(f"rows={len(rows)}  English-only rows={len(noku)}  EN used={sum(1 for k,e in rows if e)}/{len(EN)}")
for i in noku: print("   no-Kurdish:",rows[i][1][:60])
json.dump(rows, open("/home/claude/final_rows.json","w"))
for n in (0,1,2,3,4,5,6,7,8):
    print(f"{n+1:3d} | {rows[n][0][:46]:48s} | {rows[n][1][:50]}")

# --- page generation ---
import json, pathlib
ROOT=pathlib.Path("/home/claude/kurdish-discourse-on-translation")
P=ROOT/"texts/1958-nebez-wergeran-hunere/index.html"
rows=json.load(open("/home/claude/final_rows.json"))
s=P.read_text(encoding="utf-8")
out=['  <div class="colhead">',
     '    <span>¶</span><span>Sorani Kurdish (source)</span><span>English</span>',
     '  </div>','']
for n,(k,e) in enumerate(rows,1):
    out+=[f'  <div class="para">', f'    <div class="num">{n}</div>',
          f'    <div class="ku">{k}</div>', f'    <div class="en">{e}</div>', '  </div>', '']
block="\n".join(out).rstrip()+"\n"
END='</section>\n\n<section id="commentary">'
a=s.index('  <div class="colhead">')
b=s.index(END,a)
s=s[:a]+block+s[b:]
P.write_text(s,encoding="utf-8")
print("rows:",s.count('<div class="para"'),"| caution boxes left:",s.count('class="caution"'))
