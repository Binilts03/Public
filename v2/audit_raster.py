"""OCR the visually rendered cells using fixed row strips, then recompute labels."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
from PIL import Image
from factory import Board, independent

def audit(public,task,gold,facts):
    img=Image.open(public/task["image"]).convert("RGB")
    if img.size!=(760,492):raise ValueError("unexpected canvas size")
    # Remove header/lines, but do not use renderer-reported cell bounds or manifest text in recognition.
    sheet=Image.new("RGB",(780,4*84),"white")
    for i in range(4):
        y=141+i*77
        sheet.paste(img.crop((47,y+9,714,y+57)),(16,16+i*84))
    b=BytesIO();sheet.convert("L").point(lambda px: 0 if px < 115 else 255).resize((1560,672)).save(b,format="PNG",dpi=(300,300))
    r=subprocess.run(["tesseract","stdin","stdout","--psm","6","tsv"],input=b.getvalue(),check=True,
        capture_output=True,timeout=30,env={**os.environ,"OMP_THREAD_LIMIT":"1"})
    lines=[[] for _ in range(4)]
    for token in csv.DictReader(r.stdout.decode().splitlines(),delimiter="\t"):
        txt=token["text"].strip()
        if txt:
            y=int(token["top"])+int(token["height"])//2
            lines[min(3,y//168)].append((int(token["left"]),txt.upper()))
    rows=tuple(tuple(txt for _,txt in sorted(line)) for line in lines)
    return {"id":task["id"],"fields_exact":rows==tuple(map(tuple,facts["rows"])),
            "answer_exact":independent(Board(gold["family"],rows))==(gold["answer"],)
                if all(len(row)==len(facts["rows"][0]) for row in rows) else False,
            "rows":rows}

def read(path):return json.loads(path.read_text())
def main(root):
    gold={g["id"]:g for g in read(root/"private"/"gold.json")}
    facts={f["id"]:f for f in read(root/"private"/"facts.json")}
    tasks=read(root/"public"/"tasks.json")
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(lambda t:audit(root/"public",t,gold[t["id"]],facts[t["id"]]),tasks))
    print(json.dumps({"fields_exact":sum(r["fields_exact"] for r in results),
                      "answers_exact":sum(r["answer_exact"] for r in results),
                      "tasks":len(results),"failures":[r for r in results if not(r["fields_exact"] and r["answer_exact"])]},indent=2))
    if not all(r["fields_exact"] and r["answer_exact"] for r in results):raise SystemExit(1)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("dataset",type=Path);main(p.parse_args().dataset)
