import collections
import unittest
from PIL import ImageChops
from factory import FAMILIES, LABELS, flatten, groups, independent, render, rule

class FactoryTests(unittest.TestCase):
    def test_contrasts_and_classes(self):
        counts=collections.Counter()
        for family,(a,b,c) in groups(2026120402,12):
            self.assertEqual(rule(a),independent(a))
            self.assertEqual(rule(b),independent(b))
            self.assertEqual(rule(c),independent(c))
            self.assertEqual(len(rule(a)),1)
            self.assertNotEqual(rule(a),rule(b))
            self.assertEqual(rule(a),rule(c))
            self.assertEqual(a.rows,c.rows)
            self.assertEqual(flatten(a),flatten(b))
            self.assertEqual(flatten(a),flatten(c))
            if family=="unique_evidence":
                self.assertEqual(rule(a,False),rule(b,False))
            counts[family,rule(a)[0]]+=1
        self.assertEqual(set(counts),{(f,i) for f in FAMILIES for i in LABELS})
        self.assertEqual(set(counts.values()),{3})
    def test_style_changes_only_palette(self):
        for _,(a,_,c) in groups(19,2):
            aimg,abox=render(a);cimg,cbox=render(c)
            self.assertEqual(abox,cbox)
            self.assertIsNotNone(ImageChops.difference(aimg,cimg).getbbox())
    def test_seed_reproduces_payload(self):
        self.assertEqual(list(groups(171,12)),list(groups(171,12)))
