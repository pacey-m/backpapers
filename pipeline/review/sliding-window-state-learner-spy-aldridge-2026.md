# Sliding-Window State-Conditioned Position Learner on SPY (`sliding-window-state-learner-spy-aldridge-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Building AI Agents for Nonstationary Environments in Finance and Beyond (Irene Aldridge, 2026). https://arxiv.org/abs/2612.30728
- Found by: arxiv (`arxiv:2612.30728`); text used: arXiv HTML (https://arxiv.org/html/2612.30728)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's SPY application is a rule-based online learner over a four-state trend and volatility description of SPY. Its best-performing learner, the sliding-window one, can be approximated with daily closes alone, even though the paper itself says it does not propose a trading strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.49, annual return: None, annual vol: None
- Where: Table 6, Sliding-Window (W=30) learner on SPY, 2018-03-29 to 2026-11-27, 2 bp costs; cumulative return +49.8%, max drawdown -24.0%.

## Notes from extraction to coding
Compute states for every day in the ~700-session window. For each past day u whose next-day return is known (u+1 <= t), use R_{u+1}=close[u+1]/close[u]-1. The current day's state is s_t. The current position is the weight held before the decision. The first 60+ sessions have no vol bit, so return 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sliding-window-state-learner-spy-aldridge-2026 --match yes` (or `--match no --note "..."`)
