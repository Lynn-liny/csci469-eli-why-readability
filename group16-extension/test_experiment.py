"""Unit tests for monotone calibration, grouped input, and terminology."""
import itertools
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from experiment import apply_thresholds, fit_thresholds, metrics, paired_delta, read_input
from features import dunning_g2, learn_terms, syllables, term_features


class ExperimentTests(unittest.TestCase):
    def test_thresholds_against_brute_force(self):
        rng = np.random.default_rng(469)
        for _ in range(150):
            score = rng.integers(0,rng.integers(1,10),size=30)/7
            labels = rng.integers(0,3,size=len(score))
            for direction in (1,-1):
                pred,_ = apply_thresholds(score,fit_thresholds(score,labels,direction))
                z = score*direction
                c = [-np.inf,*np.unique(z)[:-1],np.inf]
                best = max(int(np.sum(((z>a).astype(int)+(z>b).astype(int))==labels))
                           for a,b in itertools.combinations_with_replacement(c,2))
                self.assertEqual((pred==labels).sum(),best)

    def test_paired_delta_and_confusion(self):
        groups = ["a","a","b","b","c","c"]
        gold = np.array([0,1,1,2,2,0])
        guess = np.array([0,0,1,0,2,2])
        got = metrics(guess,gold,guess)
        self.assertEqual(got["confusion"],[[1,0,1],[1,1,0],[1,0,1]])
        diff = paired_delta(groups,gold,guess,gold,50,469)
        self.assertAlmostEqual(diff["accuracy_delta"],.5)
        self.assertGreater(diff["macro_f1_delta"],0.)

    def test_train_term_statistics(self):
        contrast = [(0,{("bird",)})]*10 + [(2,{("eigenvector",),("bird",)})]*10
        terms, counts = learn_terms(contrast)
        self.assertEqual(list(terms),[("eigenvector",)])
        self.assertEqual(counts["graduate_documents"],10)
        self.assertGreater(dunning_g2(10,10,0,10),20.)
        text = "Eigenvector means a special vector"
        feats = term_features([(text,[("Eigenvector",11),("means",17)],0)],terms,5)
        self.assertEqual(feats["defined_term_ratio"],1.)
        self.assertAlmostEqual(feats["term_density"],.2)
        self.assertEqual(syllables("able"),2)

    def test_group_overlap_catches_case_only_duplicate(self):
        rows = [
            dict(id=str(i),question_id="q"+str(i),question=q,domain="STEM",
                 generator="GPT-4",intended_level="Elementary",text="A short text.",split=split)
            for i,(q,split) in enumerate([("What is light?","train"),("Another question?","dev"),("WHAT is light?","test")])
        ]
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)/"sample.jsonl"
            p.write_text("\n".join(json.dumps(row) for row in rows),encoding="utf8")
            with self.assertRaisesRegex(ValueError,"Normalized question"):
                read_input(p,"eliwhy")


if __name__=="__main__":
    unittest.main()
