"""Release Board v2: synthetic, paired pixel tasks with discrete answers."""
from collections import Counter
from dataclasses import dataclass, replace
from itertools import permutations
import argparse
import hashlib
import json
import os
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFont

LABELS=("A","B","D","F")
FAMILIES=("read_status","clear_hold","unique_evidence")
QUESTIONS={
    "read_status":"Which request is marked READY?",
    "clear_hold":"Which request is both APPROVED and CLEAR?",
    "unique_evidence":"Which APPROVED request has an evidence ID that appears exactly once anywhere in the table? Count all rows, including PENDING rows.",
}
HEADERS={
    "read_status":("Request","Queue status"),
    "clear_hold":("Request","Approval","Hold"),
    "unique_evidence":("Request","Approval","Evidence ID"),
}

@dataclass(frozen=True)
class Board:
    family:str
    rows:tuple
    style:int=0

def rule(b, uniqueness=True):
    counts=Counter(r[-1] for r in b.rows)
    if b.family=="read_status":
        return tuple(k for k,state in b.rows if state=="READY")
    if b.family=="clear_hold":
        return tuple(k for k,approval,hold in b.rows if approval=="APPROVED" and hold=="CLEAR")
    return tuple(k for k,approval,e in b.rows if approval=="APPROVED" and
                 (not uniqueness or counts[e]==1))

def independent(b):
    # Per-request evaluation with exhaustive conflict detection, not a Counter.
    out=set()
    for i,r in enumerate(b.rows):
        if b.family=="read_status":
            keep=r[1]=="READY"
        elif b.family=="clear_hold":
            keep=r[1:] == ("APPROVED","CLEAR")
        else:
            keep=r[1]=="APPROVED" and not any(other[-1]==r[-1] for j,other in enumerate(b.rows) if j!=i)
        if keep: out.add(r[0])
    return tuple(sorted(out))

def build(family,positions,left,right,ids,style):
    labels=list(positions)
    others=[key for key in labels if key not in (left,right)]
    if family=="read_status":
        a={k:("READY" if k==left else "WAIT",) for k in labels}
        z=dict(a);z[left],z[right]=z[right],z[left]
    elif family=="clear_hold":
        a={left:("APPROVED","CLEAR"),right:("APPROVED","HOLD"),
           others[0]:("PENDING","CLEAR"),others[1]:("PENDING","HOLD")}
        z=dict(a);z[left],z[right]=z[right],z[left]
    else:
        a={left:("APPROVED",ids[0]),right:("APPROVED",ids[1]),
           others[0]:("PENDING",ids[1]),others[1]:("PENDING",ids[2])}
        z=dict(a);z[left],z[right]=z[right],z[left]
    def rows(data): return tuple((k,*data[k]) for k in labels)
    ref=Board(family,rows(a),style)
    alt=Board(family,rows(z),style)
    return ref,alt,replace(ref,style=1-style)

def groups(seed,count,excluded=None,families=FAMILIES):
    rng=random.Random(seed)
    directions=[(a,b) for a in LABELS for b in LABELS if a!=b]
    for family in families:
        layouts=[x for x in permutations(LABELS) if x not in (excluded or {}).get(family,set())]
        if count>len(layouts): raise ValueError("not enough distinct row layouts")
        rng.shuffle(layouts)
        for i in range(count):
            if i%len(directions)==0: rng.shuffle(directions)
            left,right=directions[i%len(directions)]
            ids=tuple(rng.sample(("AX","BY","CZ","DK","FP","GW","JX","KV","MZ"),3))
            yield family,build(family,layouts[i],left,right,ids,rng.randrange(2))

def font(sz,bold=False):
    return ImageFont.truetype(str(Path(os.getenv("AUDITBOARD_FONT_DIR","/usr/share/fonts/truetype/dejavu"))/
                            ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),sz)

def render(b):
    img=Image.new("RGB",(760,492),"#ffffff" if b.style==0 else "#f5f8ff")
    d=ImageDraw.Draw(img)
    ink="#152536"; grid="#c8d4df" if b.style==0 else "#aabbd1"
    d.rectangle((24,23,28,64),fill="#167a62" if not b.style else "#4a56a8")
    d.text((44,21),"Release review",font=font(36,True),fill=ink)
    cols=(155,480) if len(b.rows[0])==2 else (145,382,625)
    for x,h in zip(cols,HEADERS[b.family]):
        d.text((x,93),h,font=font(24,True),fill=ink,anchor="mm",stroke_width=0)
    boxes=[]
    for i,row in enumerate(b.rows):
        y=141+i*77
        d.rounded_rectangle((31,y,729,y+66),radius=12,fill="#f2f6fa" if not b.style else "#ffffff",outline=grid,width=2)
        r=[]
        for x,cell in zip(cols,row):
            f=font(34,True)
            d.text((x,y+33),cell,font=f,fill=ink,anchor="mm")
            r.append(d.textbbox((x,y+33),cell,font=f,anchor="mm"))
        if any(not (32<xx0<=xx1<728 and y<yy0<=yy1<y+66) for xx0,yy0,xx1,yy1 in r):
            raise ValueError("clipped cell")
        if any(a[2]>=z[0] for a,z in zip(r,r[1:])):
            raise ValueError("overlapping cells")
        boxes.append(tuple(r))
    return img,tuple(boxes)

def flatten(b):
    return "\n".join(f"{heading}: {', '.join(sorted(r[i] for r in b.rows))}."
                     for i,heading in enumerate(HEADERS[b.family]))

def structured(b):
    h=HEADERS[b.family]
    return "\n".join("; ".join(f"{label}: {token}" for label,token in zip(h,row)) for row in b.rows)

def write(p,value):
    p.write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8")

def export(root,seed,count,excluded=None,families=FAMILIES):
    root=Path(root);root.mkdir(parents=True,exist_ok=False)
    public=root/"public";private=root/"private"
    public.mkdir();private.mkdir()
    rng=random.Random(seed^0xEC80BE)
    tasks=[];gold=[];facts=[]
    for group,(family,boards) in enumerate(groups(seed,count,excluded,families)):
        answers=[rule(b) for b in boards]
        if any(len(x)!=1 for x in answers) or answers[0]==answers[1] or answers[0]!=answers[2]:
            raise ValueError("bad contrast")
        if len(set(map(flatten,boards)))!=1:
            raise ValueError("flat transcript leaks variant")
        if family=="unique_evidence" and rule(boards[0],False)!=rule(boards[1],False):
            raise ValueError("reuse confound")
        for variant,b in zip("ABC",boards):
            expected=rule(b)
            if expected!=independent(b):
                raise ValueError("oracle mismatch")
            ident=f"{rng.getrandbits(96):024x}"; fn=ident+".png"
            img,boxes=render(b); img.save(public/fn)
            tasks.append({"id":ident,"image":fn,"question":QUESTIONS[family],
                          "sha256":hashlib.sha256((public/fn).read_bytes()).hexdigest()})
            gold.append({"id":ident,"group":group,"variant":variant,"family":family,
                         "answer":expected[0]})
            facts.append({"id":ident,"structured":structured(b),"flat":flatten(b),
                          "rows":b.rows,"boxes":boxes})
    rng.shuffle(tasks)
    write(public/"tasks.json",tasks);write(private/"gold.json",gold);write(private/"facts.json",facts)
    return len(tasks)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--groups-per-family",type=int,required=True)
    p.add_argument("--exclude-layouts-from",type=Path,action="append",default=[])
    p.add_argument("--family",choices=FAMILIES,action="append")
    a=p.parse_args()
    if a.groups_per_family<1: p.error("group count must be positive")
    excluded={}
    for source in a.exclude_layouts_from:
        prior=source/"private"
        families={r["id"]:r["family"] for r in json.loads((prior/"gold.json").read_text())}
        for r in json.loads((prior/"facts.json").read_text()):
            excluded.setdefault(families[r["id"]],set()).add(tuple(x[0] for x in r["rows"]))
    print(f"{export(a.out,a.seed,a.groups_per_family,excluded,tuple(dict.fromkeys(a.family or FAMILIES)))} tasks")
