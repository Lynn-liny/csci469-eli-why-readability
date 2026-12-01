"""Unit tests for the helpers in robustness_analyses.py."""
import unittest

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from robustness_analyses import (apply_cutoffs, partial_rho, proportion_cutoffs, strict_order, success_stats,
                             tex_num)


class RobustnessAnalysesTests(unittest.TestCase):
    def test_proportion_cutoffs_reproduce_label_shares(self):
        rng = np.random.default_rng(469)
        scores = rng.normal(size=1000)
        labels = np.repeat([0, 1, 2], [250, 600, 150])
        pred = apply_cutoffs(scores, proportion_cutoffs(scores, labels))
        np.testing.assert_allclose(np.bincount(pred, minlength=3) / len(pred), [.25, .6, .15], atol=.002)

    def test_partial_rho_removes_a_shared_length_signal(self):
        rng = np.random.default_rng(469)
        length = rng.normal(size=5000)
        level = length + rng.normal(size=5000)
        follows_length = length + .1 * rng.normal(size=5000)
        self.assertGreater(spearmanr(follows_length, level).statistic, .6)
        self.assertLess(abs(partial_rho(follows_length, level, length)), .05)

    def test_strict_order_counts_only_increasing_triples(self):
        df = pd.DataFrame({"question_id": ["a"] * 3 + ["b"] * 3 + ["c"] * 2, "intended": [0, 1, 2, 0, 1, 2, 0, 1],
                           "score": [1., 2., 3., 1., 1., 3., 5., 6.]})
        share, groups = strict_order(df, "score", ["question_id"])
        self.assertEqual(groups, 2)  # the incomplete group is dropped
        self.assertEqual(share, .5)  # a tie is not a strict increase

    def test_success_stats_compare_machine_and_human(self):
        intended = np.array([0, 1, 0, 2])  # every question has an elementary request
        perceived = np.array([0, 1, 1, 1])
        pred = np.array([0, 1, 0, 2])
        got = success_stats(["q1", "q1", "q2", "q2"], intended, perceived, pred, 20, 469)
        self.assertEqual(got["predicted_elementary_rate"], 1.)
        self.assertEqual(got["human_elementary_rate"], .5)
        self.assertEqual(got["success_minus_human"], .5)

    def test_tex_numbers_follow_the_paper_style(self):
        self.assertEqual(tex_num(.523, 3, lead=False), ".523")
        self.assertEqual(tex_num(-.032, 3, lead=False), "$-.032$")
        self.assertEqual(tex_num(9.44, 1, sign=True), "+9.4")
        self.assertEqual(tex_num(-.04, 1, sign=True), "0.0")


if __name__ == "__main__":
    unittest.main()
