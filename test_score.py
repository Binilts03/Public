import unittest
from score import score
GOLD=[{'id':str(i),'group':0,'variant':v,'answer_inr':a,'eligible_ids':ids} for i,(v,a,ids) in enumerate([('A',100,['R1']),('B',200,['R2']),('C',100,['R1'])])]

def response(i,amount,ids):
    return {'id':str(i),'answer_inr':amount,'eligible_ids':ids}

class ScoreTests(unittest.TestCase):
    def test_perfect(self):
        r=score(GOLD,[response(0,100,['R1']),response(1,200,['R2']),response(2,100,['R1'])]); self.assertEqual(r['joint_correct'],3); self.assertEqual(r['complete_groups'],1)
    def test_amount_correct_but_wrong_evidence(self):
        r=score(GOLD,[response(0,100,['R2']),response(1,200,['R2']),response(2,100,['R1'])]); self.assertEqual(r['amount_correct'],3); self.assertEqual(r['joint_correct'],2); self.assertEqual(r['complete_groups'],0)
    def test_missing_invalid_and_duplicate_ids(self):
        r=score(GOLD,[response(0,100,['R1','R1']),response(1,True,['R2'])]); self.assertEqual(r['invalid'],2); self.assertEqual(r['missing'],1); self.assertEqual(r['joint_correct'],0)
        with self.assertRaises(ValueError): score(GOLD,[response(0,100,['R1']),response(0,100,['R1'])])
    def test_shared_answer_cannot_pass_pair(self):
        r=score(GOLD,[response(i,100,['R1']) for i in range(3)]); self.assertEqual(r['joint_correct'],2); self.assertEqual(r['counterfactual_pairs'],0); self.assertEqual(r['invariance_pairs'],1)
