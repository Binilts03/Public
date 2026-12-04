import unittest
from dataclasses import replace
from PIL import ImageDraw
from pilot import groups, solve, oracle, render, validate, export, question, text_control

class PilotTests(unittest.TestCase):
    def test_hand_fixture(self):
        from pilot import Board
        b=Board('allocation',(300,200),(100,200,200),(True,True,False),((0,1),(2,)),(),0)
        self.assertEqual(solve(b),(300,(0,)))
        self.assertEqual(oracle(b),(300,(0,)))
        self.assertEqual(solve(replace(b,holds=(0,))),(0,()))
    def test_groups(self):
        gs=list(groups(20261128))
        self.assertEqual(len(gs),12)
        for a,b,c in gs:
            self.assertNotEqual(solve(a)[0],solve(b)[0]); self.assertEqual(solve(a),solve(c))
            self.assertEqual(question(a),question(b)); self.assertEqual(text_control(a),text_control(b)); self.assertEqual(text_control(a),text_control(c))
            for x in (a,b,c):
                self.assertEqual(solve(x),oracle(x)); im,geo=render(x); validate(x,im,geo)
    def test_marker_mutation(self):
        a=next(iter(groups(1)))[0]; im,g=render(a)
        x,y=g['cells'][0][a.links[0][0]]; ImageDraw.Draw(im).rectangle((x-8,y-8,x+8,y+8),fill='white')
        with self.assertRaises(ValueError): validate(a,im,g)
    def test_hold_mutation(self):
        a=next(g[0] for g in groups(1) if g[0].mechanism=='scope'); im,g=render(a)
        x,y=g['hold_x'],g['rows'][a.holds[0]]; ImageDraw.Draw(im).rectangle((x-3,y-3,x+3,y+3),fill='white')
        with self.assertRaises(ValueError): validate(a,im,g)
    def test_duplicate_evidence(self):
        from pilot import Board
        b=Board('allocation',(100,100),(100,),(True,),((0,),(0,)),(),0)
        self.assertEqual(solve(b),(0,())); self.assertEqual(oracle(b),(0,()))
    def test_determinism_and_public_separation(self):
        import tempfile, pathlib, json, hashlib
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t); export(p/'a',20261128); export(p/'b',20261128)
            def hashes(d): return {str(x.relative_to(d)):hashlib.sha256(x.read_bytes()).hexdigest() for x in d.rglob('*') if x.is_file()}
            self.assertEqual(hashes(p/'a'),hashes(p/'b'))
            tasks=json.loads((p/'a/public/tasks.json').read_text()); self.assertEqual(len(tasks),36)
            self.assertTrue(all(set(x)=={'id','image','question','text_control'} for x in tasks)); self.assertEqual(len({x['id'] for x in tasks}),36)
if __name__=='__main__': unittest.main()
