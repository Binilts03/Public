from dataclasses import dataclass, replace
from pathlib import Path
import os
import argparse, collections, hashlib, itertools, json, random
from PIL import Image, ImageDraw, ImageFont

@dataclass(frozen=True)
class Board:
    mechanism: str
    requests: tuple
    evidence: tuple
    approved: tuple
    links: tuple
    holds: tuple
    style: int

def solve(b):
    counts=collections.Counter(j for row in b.links for j in row)
    ids=tuple(i for i,row in enumerate(b.links) if row and i not in b.holds and all(b.approved[j] and counts[j]==1 for j in row) and sum(b.evidence[j] for j in row)==b.requests[i])
    return sum(b.requests[i] for i in ids),ids

def oracle(b):
    # Separate column-oriented allocation accumulation, no calls to solve().
    totals=[0]*len(b.requests); eligible=[i not in b.holds and bool(b.links[i]) for i in range(len(b.requests))]
    for j,(amount,approved) in enumerate(zip(b.evidence,b.approved)):
        users=[i for i,links in enumerate(b.links) if j in links]
        if len(users)!=1 or not approved:
            for i in users: eligible[i]=False
        elif users:
            totals[users[0]]+=amount
    ids=tuple(i for i,(ok,total,req) in enumerate(zip(eligible,totals,b.requests)) if ok and total==req)
    return sum(b.requests[i] for i in ids),ids

RULES=('Release a request only if it is outside the HOLD bracket, all linked evidence is approved, '
       'each linked evidence item belongs to exactly one request, and linked amounts sum exactly to the request. '
       'A filled dot means linked; empty cells mean no link. OK = approved; NO = rejected. All amounts are INR.')
QUESTION='What is the total amount eligible for release (INR), and which request IDs are eligible?'
def question(b): return QUESTION
def text_control(b):
    # Canonical position-free transcript: keeps text associations within each labeled record,
    # omits visual markers, their positions, and hold geometry.
    return '\n'.join(['Reconciliation workboard','Requests','Evidence','HOLD = bracket at left of requests',RULES]+[f'R{i+1}: {n:,}' for i,n in enumerate(b.requests)]+[f'E{j+1}: {n:,} {"OK" if b.approved[j] else "NO"}' for j,n in enumerate(b.evidence)])

def groups(seed):
    rng=random.Random(seed)
    for mech,tier,rep in itertools.product(('allocation','scope'),range(3),range(2)):
        for attempt in range(500):
            n=4+tier
            lengths=[rng.randint(1,min(2,tier+1)) for _ in range(n)]
            m=sum(lengths); ev=tuple(rng.randint(11,99)*100 for _ in range(m))
            cols=list(range(m)); rng.shuffle(cols); links=[]; k=0
            for length in lengths: links.append(tuple(sorted(cols[k:k+length]))); k+=length
            req=[sum(ev[j] for j in row) for row in links]
            # One incorrect total and one rejected evidence item, increasing distractors.
            req[rng.randrange(n)]+=300
            approved=[True]*m; approved[rng.randrange(m)]=False
            hold_count=tier//2+1
            hold_start=rng.randrange(n-hold_count+1)
            holds=() if mech=='allocation' else tuple(range(hold_start,hold_start+hold_count))
            a=Board(mech,tuple(req),ev,tuple(approved),tuple(links),holds,0)
            if mech=='allocation':
                i,j=rng.sample(range(n),2); other=list(links); other[i],other[j]=other[j],other[i]
                b=replace(a,links=tuple(other))
            else:
                start=rng.choice([x for x in range(n-len(holds)+1) if x!=hold_start]); b=replace(a,holds=tuple(range(start,start+len(holds))))
            c=replace(a,style=1)
            if solve(a)[0]!=solve(b)[0] and solve(a)[0]>0 and solve(b)[0]>0:
                yield a,b,c; break
        else: raise RuntimeError('unable to generate a non-degenerate group')

def render(b):
    font_dir=Path(os.environ.get('AUDITBOARD_FONT_DIR','/usr/share/fonts/truetype/dejavu'))
    font=str(font_dir/'DejaVuSans.ttf')
    bold=str(font_dir/'DejaVuSans-Bold.ttf')
    f=ImageFont.truetype(font,18); fb=ImageFont.truetype(bold,19); title=ImageFont.truetype(bold,26)
    n,m=len(b.requests),len(b.evidence); pad=32+20*b.style; pitch=95+7*b.style; rowh=47+8*b.style
    left=pad+170; top=pad+156; width=left+m*pitch+pad; height=top+n*rowh+260
    im=Image.new('RGB',(width,height),'white'); d=ImageDraw.Draw(im)
    ink='#192632'; grid='#b3bdc9' if not b.style else '#718b98'; accent='#713b72';
    d.text((pad,pad),'Reconciliation workboard',font=title,fill=ink)
    d.text((pad,top-32),'Requests',font=fb,fill=ink)
    d.text((left,top-105),'Evidence',font=fb,fill=ink)
    for j,(amount,ok) in enumerate(zip(b.evidence,b.approved)):
        cx=left+j*pitch+pitch//2
        for y,t in [(top-79,f'E{j+1}'),(top-54,f'{amount:,}'),(top-29,'OK' if ok else 'NO')]:
            d.text((cx,y),t,font=f,fill=ink,anchor='mt')
    cells=[]; rows=[]; hold_x=pad+6
    for i,req in enumerate(b.requests):
        y=top+i*rowh+rowh//2; rows.append(y); cells.append([])
        d.text((pad+27,y),f'R{i+1}',font=fb,fill=ink,anchor='lm')
        d.text((left-10,y),f'{req:,}',font=f,fill=ink,anchor='rm')
        for j in range(m):
            x=left+j*pitch+pitch//2; cells[i].append((x,y))
            d.rectangle((left+j*pitch,top+i*rowh,left+(j+1)*pitch,top+(i+1)*rowh),outline=grid,width=1)
            if j in b.links[i]: d.ellipse((x-7,y-7,x+7,y+7),fill=ink)
    # Draw explicit bracket spanning consecutive held rows; geometry is independent of color.
    if b.holds:
        ya=rows[b.holds[0]]-rowh//2+4; yb=rows[b.holds[-1]]+rowh//2-4
        d.line((hold_x+12,ya,hold_x,ya,hold_x,yb,hold_x+12,yb),fill=accent,width=4)
    d.text((pad,top+n*rowh+12),'HOLD = bracket at left of requests',font=fb,fill=ink)
    # Wrap rules using measured actual font width, to avoid clipping.
    words=RULES.split(); lines=[]; line=''
    for word in words:
        trial=(line+' '+word).strip()
        if d.textlength(trial,font=f)>width-2*pad: lines.append(line); line=word
        else: line=trial
    lines.append(line)
    for i,line in enumerate(lines): d.text((pad,top+n*rowh+44+i*25),line,font=f,fill=ink)
    if top+n*rowh+44+len(lines)*25>height: raise ValueError('rules overflow')
    return im,{'cells':cells,'rows':rows,'hold_x':hold_x}

def validate(b,im,geo):
    # Sample actual pixels at independently read cell centers (known geometry only).
    def dark(x,y):
        if not 0<=x<im.width or not 0<=y<im.height: raise ValueError('out of bounds')
        return max(im.getpixel((x,y)))<180
    detected=tuple(tuple(j for j,(x,y) in enumerate(row) if sum(dark(x+dx,y+dy) for dx,dy in itertools.product(range(-2,3),repeat=2))>=20) for row in geo['cells'])
    held=tuple(i for i,y in enumerate(geo['rows']) if sum(dark(geo['hold_x'],y+dy) for dy in range(-2,3))>=4)
    if detected!=b.links or held!=b.holds: raise ValueError('rendered relations mismatch')
    if solve(b)!=oracle(b): raise ValueError('oracle mismatch')

def export(path,seed):
    path=Path(path); pub=path/'public'; priv=path/'private'; pub.mkdir(parents=True,exist_ok=True); priv.mkdir(parents=True,exist_ok=True)
    tasks=[]; gold=[]; rng=random.Random(seed^0xA1B2)
    for gi,group in enumerate(groups(seed)):
        for variant,b in zip('ABC',group):
            im,geo=render(b); validate(b,im,geo)
            task_id=f'{rng.getrandbits(96):024x}'; fn=task_id+'.png'; im.save(pub/fn)
            amount,ids=solve(b)
            tasks.append({'id':task_id,'image':fn,'question':question(b),'text_control':text_control(b)})
            gold.append({'id':task_id,'group':gi,'variant':variant,'mechanism':b.mechanism,'answer_inr':amount,'eligible_ids':[f'R{i+1}' for i in ids]})
    rng.shuffle(tasks)
    for target,data in [(pub/'tasks.json',tasks),(priv/'answers.json',gold)]: target.write_text(json.dumps(data,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,default=20261128); p.add_argument('--out',required=True); args=p.parse_args(); export(args.out,args.seed)
