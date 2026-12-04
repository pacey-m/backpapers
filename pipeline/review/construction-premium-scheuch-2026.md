# Construction Premium: Long Best-Constructed Minus Worst-Constructed Factors (`construction-premium-scheuch-2026`)

- Outcome: **not_replicable** on 2026-12-04 (AI-generated, unverified)
- Paper: The construction premium (Christoph Scheuch, Stefan Voigt, 2026). https://arxiv.org/abs/2612.01559
- Found by: arxiv (`arxiv:2612.01559`); text used: arXiv HTML (https://arxiv.org/html/2612.01559)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper trades a long-short portfolio of stock-level factors sorted on a Bayesian posterior construction premium. Building those factors needs CRSP stock returns, market caps, exchange codes, industry codes and 170 firm characteristics, mostly accounting-based, across 23,040 portfolio-sort specifications. No free daily ETF or index price series can approximate any of this.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.56, annual return: 0.031, annual vol: None
- Where: Table 3, 'High minus low' row: out-of-sample long-short construction portfolio (decile 10 minus decile 1 by posterior construction premium, each relative to the average factor), January 1994 to December 2025, before trading costs. Mean 3.1% per year, Sharpe 1.56, CAPM alpha 3.5% per year. Net of quoted half-spreads, Table 4 reports a CAPM alpha of -1.6% per year.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review construction-premium-scheuch-2026 --match yes` (or `--match no --note "..."`)
