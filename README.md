# Quant OS

A quantitative research platform I built and run for my own trading research:
Python/FastAPI + Next.js + PostgreSQL, deployed 24/7 on a single cloud VM
behind a private mesh network, connected to Alpaca **Paper** accounts only.

I built it because I wanted to do systematic research without fooling myself.
Backtests lie by default — through survivorship, selection, multiple testing,
and the researcher's own enthusiasm — so the platform's real job is to make
self-deception structurally difficult. Everything else (the dashboard, the
allocator, the deployment) exists to serve that.

The full codebase and research registries are private since they hold live
research state; this repo documents the design with real code excerpts and
screenshots from the running system.

![Dashboard](assets/dashboard-home.png)

## How it works

- **Alphas are data, not code.** Signals are JSON-AST formulas in a restricted
  DSL — no eval, no arbitrary code — validated on real IEX daily bars.
- **Protocols freeze before results exist.** Development/validation/locked
  windows, cost assumptions, candidate grids, and acceptance criteria are
  hashed before the first computation. Changing anything afterwards means a
  new version and a new protocol.
- **The final window opens once.** A locked test requires a recorded
  authorization and a SHA-256-sealed blind prediction of the outcome, made
  before access. Opening the window twice is recorded as contamination.
- **Promotion is always a human act.** Automation may reject (with cited
  evidence) but can never promote a strategy, approve a policy, or enable
  trading. The deployment profile refuses to boot with any trading flag on.
- **Failures stay visible.** Rejected alphas remain on the leaderboard with
  their rejection reasons. The registry is append-only history, not a
  highlight reel.

## What it has found so far

The most useful outputs to date are negative results.

In August 2026 I widened the equity universe from 40 hand-picked large caps to
250 names chosen by a recorded liquidity screen, then re-ran every signal
under identical frozen protocols:

| Signal | On the screened universe | After membership-bias control | Conclusion |
|---|---|---|---|
| 12-1 momentum | dev/val/locked IC 0.008 / 0.032 / 0.098 | 0.011 / 0.012 / 0.036 | ~2/3 of the gradient was membership-timing bias; a thin real signal remains |
| Amihud illiquidity | validation IC +0.118 (best pass on record) | **−0.012** | entirely an artifact; rejected |

The mechanism: screening membership *at the end of the sample* admits names
that became liquid *because* they rallied inside the test window. The IC
gradient rising toward the screen date was the tell. The control — re-screening
membership using only data available before the test window — is now a binding
rule here for any universe construction.

Nine of eleven candidates tested in that cycle were rejected with recorded
evidence (volume-confirmed momentum, short-term reversal, 52-week-high
proximity, low volatility, Bollinger-style mean reversion, and others). The
survivors: a thin large-cap momentum tilt, and cross-asset trend on a
commodity/currency/bond/equity ETF basket — the one pass that membership bias
cannot explain, because the basket is category-defined rather than
performance-screened.

A separate preregistered study built an 11-indicator crisis panel (credit
stress, oil shock, flight-to-safety, financials, breadth, concentration, vol,
dollar, drawdown speed, trend) from ETF proxies and event-studied it against
four stress episodes including the February 2026 oil shock. Honest conclusion,
recorded with the study: it is a useful severity gauge with a modest early
edge in one episode, and not a crisis predictor — fast shocks give no
price-computable warning, which is why the defense budget goes to fail-closed
mechanics instead of forecasting.

## Safety model

```mermaid
flowchart LR
    A[Alpha DRAFT] -->|frozen protocol,\ndev+val evidence| B[TESTING]
    B -->|sealed blind prediction +\nrecorded authorization| C[Locked test\nsingle access]
    C -->|human review only| D[VALIDATED]
    D -->|human approval| E[Strategy / policy\npreview only]
    E -.->|separate milestone,\nreal-money discipline| F[Paper soak]
    B -->|evidence against| R[REJECTED\nkept visible]
    C -->|evidence against| R
```

Operationally: zero public ports (private mesh only), credentials that never
touch argv/logs/git/database (atomic 0600 writes, fingerprint-only
verification), nightly integrity-checked backups, a boot-time assertion that
all five trading flags are false, and a daily cron that appends regime /
allocation / crisis-composite readings to a tracking trail rendered in the
dashboard.

## Code excerpts

Real code from the private repo, trimmed for reading:

- [`excerpts/deployment_profile_assertion.py`](excerpts/deployment_profile_assertion.py) — fail-closed boot
- [`excerpts/regime_classifier.py`](excerpts/regime_classifier.py) — the runtime regime gate, including its documented lag failure
- [`excerpts/secret_entry_atomic_write.py`](excerpts/secret_entry_atomic_write.py) — credential handling

## Screenshots

| Alpha Lab — failures stay on the board | Daily tracking (mobile) |
|---|---|
| ![Alpha Lab](assets/alpha-lab.png) | ![Tracking](assets/mobile-tracking.png) |

## Notes

Built solo, August 2026, in an AI-assisted loop (Claude Code): I set the
milestones, review the diffs, and make every promotion decision; the assistant
drafts, tests, and deploys under that review. The same rule the platform
enforces on strategies — automation proposes, a human decides — is the rule
the project itself was built under.

Stack: Python 3.12, FastAPI, pandas/numpy, PostgreSQL 16, Alembic, Next.js 15,
Docker Compose, Playwright, Alpaca Paper API (IEX feed).

Current state: paper-only by design. Order submission stays disabled until the
surviving signals pass a paper soak run under real-money discipline — sized
limits, preregistered pass/fail criteria, fixed duration. No verdict here is a
claim about future returns.
