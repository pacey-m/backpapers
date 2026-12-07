# Risk-Adjusted Sector Momentum Top-3 (Select Sector SPDRs) (`sector-riskadj-mom-top3-zarei-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Conformal Risk Certificates for Portfolio Optimization Under Uncertainty: A Gated Reinforcement-Learning Approach (Mohammad Zarei, Amirhossein MohammadpourAzari, Moslem Habibi, 2026). https://arxiv.org/abs/2611.14699
- Found by: arxiv (`arxiv:2611.14699#sector-momentum-top-3-risk-adjusted`); text used: arXiv HTML (https://arxiv.org/html/2611.14699)
- One of several strategies in this paper: Sector momentum top-3 (risk-adjusted): Daily, rank the nine Select Sector SPDR ETFs by 60-day return divided by 20-day return volatility and hold the top three in equal weight, long-only. The paper uses this as a benchmark.
- Model: claude-opus-5-5
- Decision: replicate. The requested benchmark, a risk-adjusted momentum top-3 rotation across the nine Select Sector SPDR ETFs, needs only daily adjusted closes of liquid ETFs that have traded since 1998. Its signal is price momentum, which differs from the main entry's PPO policy with an LLM-text risk gate, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -0.006, annual return: -0.0012, annual vol: 0.202
- Where: Table 4, row 'Momentum Top-3' (no CSRC projection), out-of-sample 2019-2023, net of 10 bps costs.

## Notes from extraction to coding
Require at least 61 closes before the first decision; before then return zero weights. Use pct_change on the last 21 closes for the 20 daily returns. Break exact score ties deterministically by ticker order. Weights are always exactly 1/3 for each of the three names, so day-to-day trades happen only when the top-3 membership changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sector-riskadj-mom-top3-zarei-2026 --match yes` (or `--match no --note "..."`)
