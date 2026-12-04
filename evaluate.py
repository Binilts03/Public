"""Resumable image-only evaluation. The runner never reads the answer manifest."""
import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

INSTRUCTION='Return only JSON with integer "answer_inr" and list "eligible_ids" (request IDs).'
ENDPOINTS={
    "openrouter":("https://openrouter.ai/api/v1/chat/completions","OPENROUTER_API_KEY"),
    "ollama":("https://ollama.com/api/chat","OLLAMA_API_KEY"),
}
SMOL_ID="HuggingFaceTB/SmolVLM2-500M-Video-Instruct"
SMOL_REV="4cde9d208e19519c36917aa170fffc7e381aa0ad"

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def atomic(path,value):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8")
    tmp.replace(path)

def normalize(ident, content):
    invalid={"id":ident}
    try:
        obj=json.loads(content)
    except (TypeError, ValueError):
        return invalid
    if not isinstance(obj, dict):
        return invalid
    if set(obj)!={"answer_inr","eligible_ids"}:
        return invalid
    return {"id":ident,**obj}

def query_remote(provider, model, route, prompt, image):
    endpoint,keyname=ENDPOINTS[provider]
    token=os.environ[keyname]
    encoded=base64.b64encode(image).decode("ascii")
    if provider=="openrouter":
        conf={"allow_fallbacks":False}
        if route:
            conf["only"]=[route]
        payload={"model":model,"temperature":0,"max_tokens":256,"provider":conf,
                 "messages":[{"role":"user","content":[{"type":"text","text":prompt},
                              {"type":"image_url","image_url":{"url":"data:image/png;base64,"+encoded}}]}]}
    else:
        payload={"model":model,"stream":False,"options":{"temperature":0,"num_predict":256},
                 "messages":[{"role":"user","content":prompt,"images":[encoded]}]}
    req=Request(endpoint,data=json.dumps(payload).encode(),headers={
        "Authorization":"Bearer "+token,"Content-Type":"application/json"})
    with urlopen(req,timeout=100) as res:
        answer=json.load(res)
    if provider=="openrouter":
        return answer["choices"][0]["message"]["content"],answer.get("model"),answer.get("provider")
    return answer["message"]["content"],answer.get("model"),None

def smol():
    # Optional local baseline. No network transmission of task images.
    from io import BytesIO
    import torch
    from PIL import Image
    from transformers import AutoProcessor, AutoModelForImageTextToText
    torch.set_num_threads(4)
    processor=AutoProcessor.from_pretrained(SMOL_ID,revision=SMOL_REV)
    model=AutoModelForImageTextToText.from_pretrained(
        SMOL_ID,revision=SMOL_REV,dtype=torch.float32).eval()
    def infer(prompt, image):
        im=Image.open(BytesIO(image)).convert("RGB")
        msg=[{"role":"user","content":[{"type":"image"},{"type":"text","text":prompt}]}]
        tokens=processor(text=processor.apply_chat_template(msg,add_generation_prompt=True),
                         images=[im],return_tensors="pt")
        with torch.inference_mode():
            result=model.generate(**tokens,max_new_tokens=80,do_sample=False)
        content=processor.decode(result[0,tokens["input_ids"].shape[-1]:],skip_special_tokens=True)
        return content,SMOL_ID+"@"+SMOL_REV,"local CPU"
    return infer

def run(args):
    manifest=args.public/"tasks.json"
    tasks=read(manifest)
    if args.subset:
        selected=set(read(args.subset))
        tasks=[t for t in tasks if t["id"] in selected]
        if len(tasks)!=len(selected):
            raise ValueError("unknown ID in subset")
    config={"manifest_sha256":sha256(manifest.read_bytes()).hexdigest(),
            "subset_sha256":sha256(args.subset.read_bytes()).hexdigest() if args.subset else None,
            "provider":args.provider,"model":args.model,"route":args.route,"mode":"image",
            "instruction":INSTRUCTION,"temperature":0}
    args.out.mkdir(parents=True,exist_ok=True)
    config_path=args.out/"configuration.json"
    if config_path.exists() and read(config_path)!=config:
        raise ValueError("resume configuration differs")
    if args.provider in ENDPOINTS and not os.getenv(ENDPOINTS[args.provider][1]):
        raise SystemExit("Missing environment variable: "+ENDPOINTS[args.provider][1])
    atomic(config_path,config)
    infer=smol() if args.provider=="smolvlm2" else lambda p,i:query_remote(args.provider,args.model,args.route,p,i)
    for t in tasks[:args.limit]:
        path=args.out/(t["id"]+".json")
        if path.exists():
            continue
        name=t["image"]
        if Path(name).name!=name or name!=t["id"]+".png":
            raise ValueError("unexpected image path")
        image=(args.public/name).read_bytes()
        if sha256(image).hexdigest()!=t["sha256"]:
            raise ValueError("image checksum mismatch")
        start=time.monotonic()
        record={"id":t["id"]}
        try:
            content, returned, provider=infer(t["question"]+"\n"+INSTRUCTION,image)
            record.update(status="response",raw=content,model_reported=returned,provider_reported=provider)
        except HTTPError as error:
            if error.code in (401,402,403,429):
                raise SystemExit(f"Stopped on HTTP {error.code}; check authentication, allowance or rate limit.")
            record.update(status="http_error",http_status=error.code)
        except (URLError, TimeoutError, KeyError, ValueError) as error:
            record.update(status=type(error).__name__)
        record.update(seconds=round(time.monotonic()-start,3))
        atomic(path,record)
        print(t["id"],record["status"],record["seconds"],flush=True)
    responses=[]
    for t in tasks:
        path=args.out/(t["id"]+".json")
        if path.exists() and (item:=read(path))["status"]=="response":
            responses.append(normalize(t["id"],item.get("raw")))
    atomic(args.out/"responses.json",responses)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--public",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--provider",choices=[*ENDPOINTS,"smolvlm2"],required=True)
    p.add_argument("--model")
    p.add_argument("--route")
    p.add_argument("--limit",type=int,default=None)
    p.add_argument("--subset",type=Path)
    args=p.parse_args()
    if args.provider=="smolvlm2":
        if args.model or args.route:
            p.error("the local model and revision are pinned")
        args.model=SMOL_ID+"@"+SMOL_REV
    elif not args.model:
        p.error("remote provider requires an explicit --model")
    if args.route and args.provider!="openrouter":
        p.error("--route is only supported by OpenRouter")
    if args.limit is not None and args.limit<1:
        p.error("--limit must be positive")
    run(args)
