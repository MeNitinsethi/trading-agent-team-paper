"""Demo: run the paper team over made-up candidates. No real orders exist."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trading_team import DEMO_CANDIDATES, DISCLAIMER, PaperJournal, run_team  # noqa: E402

if __name__ == "__main__":
    print(DISCLAIMER)
    decisions = run_team(DEMO_CANDIDATES, account=1000.0)
    journal = PaperJournal()
    for d in decisions:
        print(f"{d.symbol:<8} {d.verdict:<4} score={d.score:>5}  {'; '.join(d.reasons)}")
        if d.verdict == "TAKE":
            journal.record(d)
            print(f"         paper plan: {d.shares} shares @ {d.entry}, "
                  f"stop {d.stop}, target {d.target}")
    if journal.entries:
        journal.close(0, journal.entries[0]["target"])  # simulate target hit
    print("\nPaper journal summary:", journal.summary())
    print("Kill-switch check:", run_team(DEMO_CANDIDATES, daily_loss_pct=2.5)[0].reasons)
    print(DISCLAIMER)
