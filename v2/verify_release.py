"""Recompute all Release Board evidence independently of the online evaluator."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from itertools import combinations
import json

ROOT=Path(__file__).resolve().parent.parent
def read(path):
    return json.loads(path.read_text())
def verify(data, group_count):
    root=ROOT/data
    gold=read(root/'private/gold.json')
    fields={x['id']:x['rows'] for x in read(root/'private/facts.json')}
    files=read(root/'public/tasks.json')
    expected={x["id"]:x["answer"] for x in gold}
    assert len(expected)==len(gold)==len(files)==group_count*3
    assert set(expected)=={x['id'] for x in files}
    assert len({x['sha256'] for x in files})==len(files)
    for entry in files:
        assert set(entry)=={"id","image","question","sha256"}
        assert sha256((root/'public'/entry['image']).read_bytes()).hexdigest()==entry['sha256']
    grouped=defaultdict(dict)
    layouts=defaultdict(set)
    for g in gold:
        rows=fields[g["id"]]
        layouts[g['family']].add(tuple(r[0] for r in rows))
        if g["family"]=="read_status":
            candidates={r[0] for r in rows if r[1]=="READY"}
        else:
            approval={r[0] for r in rows if r[1]=="APPROVED"}
            no_hold={r[0] for r in rows if r[2]=="CLEAR"}
            assert len(approval)==len(no_hold)==2
            candidates=approval&no_hold
        assert candidates=={g["answer"]}
        grouped[g['group']][g["variant"]]=(g['answer'],rows)
    assert len(grouped)==group_count
    for group in grouped.values():
        assert group.keys()=={"A","B","C"}
        (aa,a),(bb,b),(cc,c)=(group[k] for k in "ABC")
        assert a==c and aa==cc and aa!=bb
        assert all(Counter(x)==Counter(y) for x,y in zip(zip(*a),zip(*b)))
    ra=read(root/'raster-audit.json')
    assert ra['tasks']==ra['fields_exact']==ra['answers_exact']==len(gold)
    return gold,layouts

def measure(gold,out):
    expected={g['id']:g for g in gold}
    all_records={}
    for f in out.glob('image-*.json'):
        r=read(f)
        assert r['id'] in expected and r['id'] not in all_records
        assert r['mode']=='image' and r['model']=='Qwen3-VL-2B-Instruct-Q8_0'
        all_records[r['id']]=r
    report={}
    for family in ("read_status","clear_hold"):
        cases=[g for g in gold if g['family']==family]
        variant=defaultdict(dict)
        ids=Counter(g['answer'] for g in cases)
        counts=Counter(total=len(cases))
        for case in cases:
            r=all_records.get(case['id'])
            answer=None if not r else r['answer']
            counts.update(returned=int(r is not None),valid=int(answer in ('A','B','D','F')),exact=int(answer==case['answer']))
            variant[case['group']][case['variant']]=answer==case['answer']
        counts.update(groups=len(variant),ab_correct=sum(x['A'] and x['B'] for x in variant.values()),abc_correct=sum(all(x.values()) for x in variant.values()))
        report[family]={**counts,'majority_count':max(ids.values())}
    return report

if __name__=='__main__':
    current,g1=verify('run-release-core-pilot',4)
    held,g2=verify('run-release-core-holdout',36)
    assert not any(set(g1[f])&set(g2[f]) for f in g1)
    print('Raster, oracle, ablation, palette invariance, pixel hashes and pilot/holdout layout isolation: PASS.')
    print(json.dumps(measure(held, ROOT/'run-release-core-holdout-results'),indent=2))
