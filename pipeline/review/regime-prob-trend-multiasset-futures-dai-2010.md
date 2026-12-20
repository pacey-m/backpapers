# Regime-Probability Trend Rule on Multi-Asset Futures (`regime-prob-trend-multiasset-futures-dai-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Trend Following Trading under a Regime Switching Model (Min Dai, Qi Zhang, Qiji Jim Zhu, 2010). https://doi.org/10.1137/090770552
- Found by: openalex (`doi:10.1137/090770552#regime-probability-trend-on-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://epubs.siam.org/doi/pdf/10.1137/090770552)
- One of several strategies in this paper: Regime-probability trend on futures: Apply the same filtered bull-probability rule with 0.70/0.30 hysteresis thresholds, long or flat, to ES=F, ZN=F, GC=F, CL=F and 6E=F separately, each with weight 0.2, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a bull-probability filter with entry and exit thresholds. It can be built from daily futures returns and applied to five futures across asset classes, which is distinct from the main entry on a single equity index.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rule 3 is awkwardly worded: use sigma = std of daily returns in the window, mu_b = +0.06*sigma, mu_r = -0.06*sigma (daily). Compute the filter from scratch each day over the window (or recursively). Track the position state per instrument; with fewer than 100 returns of history, stay flat. Weight is 0.2 per held future, 0 otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-prob-trend-multiasset-futures-dai-2010 --match yes` (or `--match no --note "..."`)
