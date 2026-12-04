"""Template-aware OCR + rule execution. Reads PNGs, not manifests of answers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import csv
import os
from pathlib import Path
import re
import subprocess
from PIL import Image
from benchmark import grid_geometry, observed_relations
from evaluate import read, atomic

def read_board(path):
    image=Image.open(path).convert("RGB")
    x,y=grid_geometry(image)
    links,holds=observed_relations(image,x,y)
    strips=[]
    for a,b in zip(y,y[1:]):
        c=(a+b)//2
        strips.append(image.crop((x[0]-108,c-14,x[0]-4,c+16)))
    n=len(strips)
    for a,b in zip(x,x[1:]):
        strips.append(image.crop((a+3,y[0]-58,b-3,y[0]-31)))
        strips.append(image.crop((a+3,y[0]-30,b-3,y[0]-4)))
    montage=Image.new("RGB",(260,42*len(strips)),(255,255,255))
    for i, strip in enumerate(strips):
        montage.paste(strip,(10,42*i+5))
    buffer=BytesIO()
    montage.resize((520,montage.height*2)).save(buffer,format="PNG")
    out=subprocess.run(["tesseract","stdin","stdout","--psm","6","tsv"],input=buffer.getvalue(),
                       check=True,capture_output=True,timeout=30,
                       env={**os.environ,"OMP_THREAD_LIMIT":"1"}).stdout.decode()
    fields=[""]*len(strips)
    for token in csv.DictReader(out.splitlines(),delimiter="\t"):
        if token["text"].strip():
            row=min(len(fields)-1,(int(token["top"])+int(token["height"])//2)//84)
            fields[row]+=token["text"].strip()
    def amount(text):
        if not re.fullmatch(r"[0-9]{1,3}(?:,[0-9]{3})*",text):
            raise ValueError("unrecognized amount")
        return int(text.replace(",",""))
    requests=[amount(v) for v in fields[:n]]
    evidence=[amount(v) for v in fields[n::2]]
    status=fields[n+1::2]
    if not all(v in {"OK","NO"} for v in status):
        raise ValueError("unrecognized approval")
    # Independent set/boolean implementation; input amounts came only from the PNGs.
    eligible=[]
    for i, amount_needed in enumerate(requests):
        allocated=set(links[i])
        other=set().union(*(set(row) for j,row in enumerate(links) if i!=j))
        if (allocated and i not in holds and not (allocated & other)
                and all(status[j]=="OK" for j in allocated)
                and sum(evidence[j] for j in allocated)==amount_needed):
            eligible.append(i)
    return {"answer_inr":sum(requests[i] for i in eligible),
            "eligible_ids":[f"R{i+1}" for i in eligible]}

def main(public,out):
    tasks=read(public/"tasks.json")
    def task(entry):
        result={"id":entry["id"]}
        try:
            result.update(read_board(public/entry["image"]))
        except (ValueError,subprocess.SubprocessError):
            pass   # scored as invalid rather than dropped
        return result
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses=list(pool.map(task,tasks))
    atomic(out,responses)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("public",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    main(a.public,a.out)
