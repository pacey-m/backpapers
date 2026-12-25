# Analysts' Long-Term Growth Forecasts: Buy Low Expectations, Sell High (`expected-growth-laporta-1996`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Expectations and the Cross-Section of Stock Returns (RAFAEL LA PORTA, 1996). https://doi.org/10.1111/j.1540-6261.1996.tb05223.x
- Found by: openalex (`doi:10.2307/2329535`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy ranks stocks by analysts' long-term earnings growth forecasts, which daily price data cannot provide. A price-only proxy such as long-term reversal would test a different paper's idea.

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
      `python -m pipeline review expected-growth-laporta-1996 --match yes` (or `--match no --note "..."`)
