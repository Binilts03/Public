import unittest
from evaluate import normalize

class EvaluationTests(unittest.TestCase):
    def test_strict_output(self):
        self.assertEqual(normalize("t",'{"answer_inr": 4, "eligible_ids": ["R1"]}'),
                         {"id":"t","answer_inr":4,"eligible_ids":["R1"]})
        for bad in ("",None,"a response","[]",'{"answer_inr":4, "eligible_ids":[], "extra":1}'):
            self.assertEqual(normalize("t",bad),{"id":"t"})
