"""Trading Agent Team - PAPER ONLY.

Original code. Screener / analyst / risk / judge agents over made-up
candidates. There is no broker code and no way to place a real order.
No investment advice and no return promises. Stdlib only.
"""
from __future__ import annotations

from dataclasses import dataclass, field

DISCLAIMER = (
    "PAPER ONLY: simulated decisions on made-up candidates. "
    "No real orders, no investment advice, no return promises."
)


@dataclass
class Candidate:
    symbol: str
    price: float
    momentum_pct: float      # recent trend strength, percent
    volume_ratio: float      # today's volume vs its average
    volatility_pct: float    # typical daily move, percent
    trend_up: bool = True


DEMO_CANDIDATES = [
    Candidate("ALPHA", 50.0, momentum_pct=6.0, volume_ratio=1.8, volatility_pct=2.0),
    Candidate("BETA", 20.0, momentum_pct=1.0, volume_ratio=0.7, volatility_pct=1.5),
    Candidate("GAMMA", 120.0, momentum_pct=9.0, volume_ratio=2.4, volatility_pct=6.5),
    Candidate("DELTA", 35.0, momentum_pct=4.5, volume_ratio=1.4, volatility_pct=2.5,
              trend_up=False),
    Candidate("EPSILON", 80.0, momentum_pct=5.0, volume_ratio=1.6, volatility_pct=2.2),
]


def screener(candidates, min_momentum=3.0, min_volume_ratio=1.2,
             max_volatility=5.0):
    """Agent 1: keep only liquid, trending, not-too-wild candidates."""
    kept, dropped = [], []
    for c in candidates:
        reasons = []
        if c.momentum_pct < min_momentum:
            reasons.append("weak momentum")
        if c.volume_ratio < min_volume_ratio:
            reasons.append("low volume")
        if c.volatility_pct > max_volatility:
            reasons.append("volatility too high")
        if not c.trend_up:
            reasons.append("trend not up")
        (dropped if reasons else kept).append((c, reasons))
    return kept, dropped


def analyst_score(candidate: Candidate) -> float:
    """Agent 2: weighted 0-100 score. Transparent, not a prediction."""
    momentum_part = min(candidate.momentum_pct / 10.0, 1.0) * 50
    volume_part = min(candidate.volume_ratio / 2.5, 1.0) * 30
    calm_part = max(0.0, 1.0 - candidate.volatility_pct / 8.0) * 20
    return round(momentum_part + volume_part + calm_part, 1)


def position_size(account: float, risk_pct: float, entry: float, stop: float) -> int:
    """Agent 3a: fixed-fractional sizing. Risk a set % if the stop is hit."""
    if account <= 0 or risk_pct <= 0:
        raise ValueError("account and risk_pct must be positive")
    per_share_risk = abs(entry - stop)
    if per_share_risk == 0:
        raise ValueError("entry and stop must differ")
    risk_budget = account * risk_pct / 100.0
    return int(risk_budget // per_share_risk)


def risk_check(candidate: Candidate, account: float, risk_pct: float = 1.0) -> dict:
    """Agent 3b: propose stop/target/size, or veto with a reason."""
    stop = round(candidate.price * 0.96, 2)     # 4% below entry
    target = round(candidate.price * 1.08, 2)   # 2R target
    shares = position_size(account, risk_pct, candidate.price, stop)
    if shares < 1:
        return {"approved": False, "reason": "position size rounds to zero",
                "shares": 0, "stop": stop, "target": target}
    if shares * candidate.price > account:
        return {"approved": False, "reason": "position exceeds account size",
                "shares": shares, "stop": stop, "target": target}
    return {"approved": True, "reason": "risk within limits",
            "shares": shares, "stop": stop, "target": target}


@dataclass
class Decision:
    symbol: str
    verdict: str            # "TAKE" or "DROP" (paper only)
    score: float
    reasons: list
    shares: int = 0
    entry: float = 0.0
    stop: float = 0.0
    target: float = 0.0


def judge(candidate: Candidate, account: float, min_score: float = 55.0) -> Decision:
    """Agent 4: TAKE only when analyst score AND risk both pass."""
    score = analyst_score(candidate)
    risk = risk_check(candidate, account)
    reasons = [f"analyst score {score}/100", f"risk: {risk['reason']}"]
    if score < min_score:
        reasons.append(f"score below {min_score} threshold")
        return Decision(candidate.symbol, "DROP", score, reasons)
    if not risk["approved"]:
        return Decision(candidate.symbol, "DROP", score, reasons)
    return Decision(candidate.symbol, "TAKE", score, reasons,
                    shares=risk["shares"], entry=candidate.price,
                    stop=risk["stop"], target=risk["target"])


def kill_switch(daily_loss_pct: float, consecutive_losses: int,
                max_daily_loss_pct: float = 2.0, max_consecutive: int = 3) -> dict:
    """Stop-the-team rules. Checked before any new paper decision."""
    if daily_loss_pct >= max_daily_loss_pct:
        return {"halted": True, "reason": "daily loss limit reached"}
    if consecutive_losses >= max_consecutive:
        return {"halted": True, "reason": "consecutive loss limit reached"}
    return {"halted": False, "reason": "within limits"}


@dataclass
class PaperJournal:
    """Paper trade log with R-multiple accounting. Simulated money only."""
    entries: list = field(default_factory=list)

    def record(self, decision: Decision):
        if decision.verdict != "TAKE":
            raise ValueError("only TAKE decisions are journalled as paper trades")
        entry = {"symbol": decision.symbol, "entry": decision.entry,
                 "stop": decision.stop, "target": decision.target,
                 "shares": decision.shares, "exit": None, "r_multiple": None}
        self.entries.append(entry)
        return entry

    def close(self, index: int, exit_price: float) -> dict:
        entry = self.entries[index]
        risk_per_share = abs(entry["entry"] - entry["stop"])
        entry["exit"] = exit_price
        entry["r_multiple"] = round((exit_price - entry["entry"]) / risk_per_share, 2)
        return entry

    def summary(self) -> dict:
        closed = [e for e in self.entries if e["r_multiple"] is not None]
        return {"paper_trades": len(self.entries), "closed": len(closed),
                "total_r": round(sum(e["r_multiple"] for e in closed), 2)}


def run_team(candidates, account: float = 1000.0,
             daily_loss_pct: float = 0.0, consecutive_losses: int = 0):
    """Full paper pipeline. Kill switch first, then screen, then judge."""
    halt = kill_switch(daily_loss_pct, consecutive_losses)
    if halt["halted"]:
        return [Decision("ALL", "DROP", 0.0, [f"kill switch: {halt['reason']}"])]
    kept, dropped = screener(candidates)
    decisions = [Decision(c.symbol, "DROP", analyst_score(c),
                          [f"screener: {', '.join(r)}"]) for c, r in dropped]
    decisions += [judge(c, account) for c, _r in kept]
    order = {c.symbol: i for i, c in enumerate(candidates)}
    return sorted(decisions, key=lambda d: order[d.symbol])
