import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from trading_team import (  # noqa: E402
    DEMO_CANDIDATES, DISCLAIMER, Candidate, PaperJournal, analyst_score,
    judge, kill_switch, position_size, risk_check, run_team, screener,
)


class TestTradingTeamPaper(unittest.TestCase):
    def test_disclaimer_is_explicit(self):
        self.assertIn("PAPER ONLY", DISCLAIMER)
        self.assertIn("No real orders", DISCLAIMER)

    def test_screener_filters(self):
        kept, dropped = screener(DEMO_CANDIDATES)
        kept_symbols = [c.symbol for c, _ in kept]
        self.assertIn("ALPHA", kept_symbols)
        self.assertNotIn("BETA", kept_symbols)    # weak momentum, low volume
        self.assertNotIn("GAMMA", kept_symbols)   # volatility too high
        self.assertTrue(dropped)

    def test_analyst_score_bounds(self):
        for c in DEMO_CANDIDATES:
            self.assertGreaterEqual(analyst_score(c), 0)
            self.assertLessEqual(analyst_score(c), 100)

    def test_position_size_fixed_fractional(self):
        # 1% of 1000 = 10 budget; risk per share 2 -> 5 shares.
        self.assertEqual(position_size(1000.0, 1.0, 50.0, 48.0), 5)

    def test_position_size_rejects_equal_entry_stop(self):
        with self.assertRaises(ValueError):
            position_size(1000.0, 1.0, 50.0, 50.0)

    def test_risk_check_approves_sensible_candidate(self):
        result = risk_check(DEMO_CANDIDATES[0], account=1000.0)
        self.assertTrue(result["approved"])
        self.assertGreater(result["shares"], 0)
        self.assertLess(result["stop"], DEMO_CANDIDATES[0].price)
        self.assertGreater(result["target"], DEMO_CANDIDATES[0].price)

    def test_judge_take_and_drop(self):
        strong = Candidate("STRONG", 50.0, 8.0, 2.2, 2.0)
        weak = Candidate("WEAK", 50.0, 3.0, 1.2, 4.9)
        self.assertEqual(judge(strong, 1000.0).verdict, "TAKE")
        self.assertEqual(judge(weak, 1000.0).verdict, "DROP")

    def test_kill_switch_rules(self):
        self.assertTrue(kill_switch(2.0, 0)["halted"])
        self.assertTrue(kill_switch(0.0, 3)["halted"])
        self.assertFalse(kill_switch(0.5, 1)["halted"])

    def test_run_team_kill_switch_blocks_all(self):
        decisions = run_team(DEMO_CANDIDATES, daily_loss_pct=5.0)
        self.assertEqual(len(decisions), 1)
        self.assertEqual(decisions[0].verdict, "DROP")

    def test_paper_journal_r_multiple(self):
        journal = PaperJournal()
        decision = judge(Candidate("STRONG", 50.0, 8.0, 2.2, 2.0), 1000.0)
        journal.record(decision)
        closed = journal.close(0, decision.target)  # 2R target
        self.assertEqual(closed["r_multiple"], 2.0)
        self.assertEqual(journal.summary()["total_r"], 2.0)


if __name__ == "__main__":
    unittest.main()
