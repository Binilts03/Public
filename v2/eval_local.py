"""Paired local multimodal calibration. Answer files are read only by the scorer."""
import argparse
import base64
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request,urlopen

from factory import LABELS,write
MODEL="Qwen3-VL-2B-Instruct-Q8_0"
URL="http://127.0.0.1:17807/v1/chat/completions"
SCHEMA={"type":"object","properties":{"request_id":{"type":"string","enum":list(LABELS)}},
        "required":["request_id"],"additionalProperties":False}
def read(path):return json.loads(path.read_text())

def ask(task,source,mode):
    question=task["question"]+"\nReturn exactly one request ID as JSON with the key request_id."
    if mode=="image":
        body=source.read_bytes()
        if hashlib.sha256(body).hexdigest()!=task["sha256"]:raise ValueError("image mismatch")
        content=[{"type":"image_url","image_url":{"url":"data:image/png;base64,"+base64.b64encode(body).decode()}},
                 {"type":"text","text":question}]
    else:
        content=[{"type":"text","text":source+"\n"+question}]
    req={"model":MODEL,"temperature":0,"max_tokens":48,"seed":20261204,
         "response_format":{"type":"json_object","schema":SCHEMA},"messages":[{"role":"user","content":content}]}
    start=time.monotonic()
    with urlopen(Request(URL,data=json.dumps(req).encode(),headers={"Content-Type":"application/json"}),timeout=180) as r:
        response=json.load(r)
    if response.get("model")!=MODEL:raise RuntimeError("unexpected model")
    raw=response["choices"][0]["message"]["content"]
    try:
        obj=json.loads(raw)
        answer=obj.get("request_id") if set(obj)=={"request_id"} else None
    except (TypeError,ValueError,AttributeError):answer=None
    return {"id":task["id"],"model":MODEL,"mode":mode,"response":raw,
            "answer":answer if answer in LABELS else None,"seconds":round(time.monotonic()-start,3)}

def main(root,out,groups_per_family,controls):
    out.mkdir(parents=True,exist_ok=True)
    contract={"model":MODEL,"image_minimum_tokens":512,"seed":20261204,
              "max_tokens":48,"schema":SCHEMA,"groups_per_family":groups_per_family,"controls":controls,
              "public_sha256":hashlib.sha256((root/"public"/"tasks.json").read_bytes()).hexdigest(),
              "facts_sha256":hashlib.sha256((root/"private"/"facts.json").read_bytes()).hexdigest(),
              "gold_sha256":hashlib.sha256((root/"private"/"gold.json").read_bytes()).hexdigest()}
    config=out/"configuration.json"
    if config.exists() and read(config)!=contract:
        raise ValueError("resume configuration differs")
    if not config.exists() and any(out.glob("*.json")):
        raise ValueError("output already contains unbound responses")
    write(config,contract)
    gold=read(root/"private"/"gold.json")
    facts={r["id"]:r for r in read(root/"private"/"facts.json")}
    tasks=read(root/"public"/"tasks.json")
    goldidx={x["id"]:x for x in gold}
    family_groups={}
    for g in gold:family_groups.setdefault(g["family"],set()).add(g["group"])
    selected=set().union(*(set(sorted(groups)[:groups_per_family]) for groups in family_groups.values()))
    for mode in ("structured","image") if controls else ("image",):
        for t in tasks:
            g=goldidx[t["id"]]
            if mode=="image" and g["group"] not in selected:continue
            if mode=="structured" and (g["variant"]=="C" or g["group"]!=min(family_groups[g["family"]])):continue
            f=out/(mode+"-"+t["id"]+".json")
            if not f.exists():
                v=ask(t,root/"public"/t["image"] if mode=="image" else facts[t["id"]]["structured"],mode)
                tmp=f.with_suffix(".tmp")
                write(tmp,v)
                tmp.replace(f)
                print(mode,g["family"],g["group"],g["variant"],v["answer"],g["answer"],v["seconds"],flush=True)
    summary={}
    joint={}
    for fn in out.glob("*-*.json"):
        if len(fn.stem.split("-")[-1])!=24:continue
        r=read(fn);g=goldidx[r["id"]]
        key=(r["mode"],g["family"])
        agg=summary.setdefault("/".join(key),Counter())
        agg.update(total=1, valid=int(r["answer"] is not None), correct=int(r["answer"]==g["answer"]))
        joint.setdefault((r["mode"],g["family"],g["group"]),{})[g["variant"]]=r["answer"]==g["answer"]
    for (mode,family,g),rows in joint.items():
        if {"A","B"}<=rows.keys():summary[mode+"/"+family].update(ab_total=1,ab_correct=int(rows["A"] and rows["B"]))
        if {"A","B","C"}<=rows.keys():summary[mode+"/"+family].update(abc_total=1,abc_correct=int(all(rows.values())))
    write(out/"summary.json",summary)
    print(json.dumps(summary),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--dataset",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--groups-per-family",type=int,required=True);p.add_argument("--controls",action="store_true")
    a=p.parse_args();main(a.dataset,a.out,a.groups_per_family,a.controls)
