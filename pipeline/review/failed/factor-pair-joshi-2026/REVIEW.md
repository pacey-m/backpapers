# Market-Hedged Momentum and Low-Volatility Factor Pair (`factor-pair-joshi-2026`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Optimal Factor Portfolio Construction in the BSE 500 Universe (Joshi Ajay, 2026). https://doi.org/10.5281/zenodo.25552917
- Found by: openalex (`doi:10.5281/zenodo.25552917`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies monthly factor allocations, which can be loosely tested with long-lived US factor ETFs. Only the abstract is available and it names no winning mix, so the specific pair and the market hedge are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights with no lookback. Return the full target weights on every month-end call, including the first one. No scaling or volatility adjustment.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-pair-joshi-2026 --match yes` (or `--match no --note "..."`)
