# Trading Agent Team (Paper Only)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MeNitinsethi/trading-agent-team-paper/blob/main/notebook.ipynb)

Screener, analyst, risk manager and judge agents decide TAKE or DROP — on paper, with a journal and a kill switch.

> **PAPER ONLY. Made-up candidates, simulated decisions, no broker connection, no real orders, no investment advice, and no promise or expectation of returns.**

## The story, in plain words

Professional trading desks separate jobs for a reason: one person finds candidates, another analyses them, a risk manager can veto anything too big, and a final judge decides. This project models that team as four small agents over made-up candidates. Every decision is written to a paper journal, position size comes from a fixed risk rule, and a kill switch stops the team after a bad day. Nothing here can place a real order — there is no broker code at all.

## Why this is used

The valuable lesson in trading systems is not prediction, it is process: screening discipline, position sizing, vetoes, journaling and stopping rules. A paper team lets you practise and audit that process with zero financial risk.

## Where else this pattern is usable

Teaching agent-team design and risk discipline, prototyping decision pipelines, interview walkthroughs of guardrails, and as a template for any approve/veto workflow (credit, hiring, content) where one agent proposes and another can block.

## How Nitin can explain he worked on it

> "I built a four-agent decision pipeline — screener, analyst scoring, risk veto with fixed-fractional position sizing, and a judge that needs agreement before a paper trade is journalled — plus kill-switch rules on daily loss and losing streaks. It is paper-only, and I can explain why the journal and the veto matter more than the entry signal."

## Architecture

Candidates -> Screener (liquidity/momentum/volatility filters) -> Analyst (weighted score) -> Risk (position size from account risk %, veto if invalid) -> Judge (TAKE only if score and risk pass) -> PaperJournal (entry, stop, target, R-multiple on close). Kill switch checked before any new decision.

```text
src/trading_team.py   core logic (original code, stdlib + numpy only)
src/demo.py            runnable demo, offline, no paid APIs
tests/                 unittest suite (run it below)
notebook.ipynb         guided walkthrough with numbers and charts
```

## Run it

```bash
pip install -r requirements.txt
python src/demo.py
python -m unittest discover -s tests -v
```

Everything runs offline. There are no API keys, no network calls and no
paid services. Open `notebook.ipynb` for the explained walkthrough.

## Inspiration credit

Inspired by the project list in the Instagram series **'30 AI Projects'**
by **@jaggs.hq**, credited here as a reference for the idea only. All code,
text and data in this repository are original and written from scratch;
no third-party code was copied.
