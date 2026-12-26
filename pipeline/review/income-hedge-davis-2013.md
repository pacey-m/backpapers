# Portfolio Choice Hedged Against Occupation-Level Income Shocks (`income-hedge-davis-2013`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Occupation-Level Income Shocks and Asset Returns: Their Covariance and Implications for Portfolio Choice (Steven J. Davis, Paul Willen, 2013). https://doi.org/10.1142/s2010139213500110
- Found by: openalex (`doi:10.1142/s2010139213500110`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's portfolio rule depends on how occupation-level labor income shocks, estimated from Current Population Survey microdata, co-move with asset returns. No free daily price series carries that information, and without it the rule reduces to a generic mean-variance allocation that would not test the paper's idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review income-hedge-davis-2013 --match yes` (or `--match no --note "..."`)
