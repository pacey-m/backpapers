# Bankruptcy Risk (O-Score) Long-Short (`bankruptcy-risk-dichev-1998`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Is the Risk of Bankruptcy a Systematic Risk? (Ilia D. Dichev, 1998). https://doi.org/10.1111/0022-1082.00046
- Found by: openalex (`doi:10.1111/0022-1082.00046`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy ranks stocks by accounting-based bankruptcy scores (Ohlson O-score and Altman Z), which need balance-sheet and income-statement data. Daily prices cannot provide these, and a price-only distress proxy would test a different signal, such as volatility or past returns.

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
      `python -m pipeline review bankruptcy-risk-dichev-1998 --match yes` (or `--match no --note "..."`)
