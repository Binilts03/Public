"""Fail-closed readiness rule frozen before scoring the two-family pilot."""
from pathlib import Path
import json
import sys

def read(p): return json.loads(Path(p).read_text())

def main(pilot,heldout,results):
    summary=read(results/"summary.json")
    raster=[read(r/"raster-audit.json") for r in (pilot,heldout)]
    simple=summary["image/read_status"]
    advanced=summary["image/clear_hold"]
    controls=[summary["structured/"+f] for f in ("read_status","clear_hold")]
    observed={
       "raster_fields_and_answers":all(x["tasks"]==x["fields_exact"]==x["answers_exact"] for x in raster),
       "status_correct":simple.get("correct",0),"status_total":simple["total"],
       "hold_pairs_correct":advanced.get("ab_correct",0),"hold_pairs_total":advanced["ab_total"],
       "structured_correct":sum(x.get("correct",0) for x in controls),
       "structured_total":sum(x["total"] for x in controls),
    }
    observed["gate_passed"]=observed["raster_fields_and_answers"] and (
        observed["status_total"]==6 and observed["status_correct"]>=4 and
        observed["hold_pairs_total"]==2 and observed["hold_pairs_correct"]>=1 and
        observed["structured_total"]==4 and observed["structured_correct"]==4)
    (results/"gate.json").write_text(json.dumps(observed,indent=2)+"\n")
    print(observed,flush=True)
    if not observed["gate_passed"]:raise SystemExit(3)

if __name__=="__main__":main(*(Path(x) for x in sys.argv[1:]))
