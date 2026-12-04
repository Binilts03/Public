from collections import Counter
import unittest
from benchmark import triplets, verify_image
from pilot import oracle, render, solve

class BenchmarkTests(unittest.TestCase):
    def test_design_and_solvers(self):
        counts=Counter()
        balance=Counter()
        for tier,(a,b,c) in triplets(20261204):
            counts[a.mechanism,tier]+=1
            balance[solve(a)[0] < solve(b)[0]] += 1
            self.assertNotEqual(solve(a)[0],solve(b)[0])
            self.assertEqual(solve(a),solve(c))
            self.assertNotEqual(a.style,c.style)
            self.assertEqual(a.style,b.style)
            for board in (a,b,c):
                self.assertEqual(solve(board),oracle(board))
        self.assertEqual(len(counts),9)
        self.assertEqual(set(counts.values()),{6})
        self.assertEqual(set(balance.values()),{27})
    def test_reuse_is_real(self):
        for _,(a,b,_) in triplets(7):
            if a.mechanism=="reuse":
                mx=lambda board: max(Counter(j for row in board.links for j in row).values())
                self.assertEqual({mx(a),mx(b)},{1,2})
    def test_pixel_mutation(self):
        _,(a,_,_) = next(triplets(32))
        im, geo=render(a)
        verify_image(a,im)
        row=next(i for i,r in enumerate(a.links) if r)
        x,y=geo["cells"][row][a.links[row][0]]
        im.putpixel((x,y),(255,255,255))
        with self.assertRaisesRegex(ValueError,"rendered relation"):
            verify_image(a,im)
