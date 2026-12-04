"""Offline, exact scoring; no provider access. Input: one JSON response object per task."""
import argparse, json
from pathlib import Path

def score(gold,responses):
    by_id={x['id']:x for x in gold}
    if len(by_id)!=len(gold): raise ValueError('duplicate gold ID')
    observed={}
    for x in responses:
        if not isinstance(x,dict) or x.get('id') not in by_id or x['id'] in observed:
            raise ValueError('unknown, malformed or duplicate response ID')
        observed[x['id']]=x
    groups={}; amount_correct=evidence_correct=joint_correct=invalid=missing=0
    for id,g in by_id.items():
        x=observed.get(id); ac=ec=False
        if x is None: missing+=1
        else:
            a=x.get('answer_inr'); ids=x.get('eligible_ids')
            if type(a) is not int or not isinstance(ids,list) or not all(isinstance(i,str) for i in ids) or len(set(ids))!=len(ids): invalid+=1
            else: ac=a==g['answer_inr']; ec=set(ids)==set(g['eligible_ids'])
        amount_correct+=ac; evidence_correct+=ec; joint_correct+=ac and ec
        group=groups.setdefault(g['group'],{})
        if g['variant'] in group: raise ValueError('duplicate variant')
        group[g['variant']]=ac and ec
    if any(set(g)!=set('ABC') for g in groups.values()): raise ValueError('incomplete gold group')
    return {'tasks':len(gold),'groups':len(groups),'amount_correct':amount_correct,'evidence_correct':evidence_correct,'joint_correct':joint_correct,'missing':missing,'invalid':invalid,'counterfactual_pairs':sum(g['A'] and g['B'] for g in groups.values()),'invariance_pairs':sum(g['A'] and g['C'] for g in groups.values()),'complete_groups':sum(all(g.values()) for g in groups.values())}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('gold',type=Path); p.add_argument('responses',type=Path); a=p.parse_args(); print(json.dumps(score(json.loads(a.gold.read_text()),json.loads(a.responses.read_text())),indent=2))
