# Probability of Informed Trading and Stock Returns (`pin-easley-2002`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Is Information Risk a Determinant of Asset Returns? (David A. Easley, Soeren Hvidkjaer, Maureen O’Hara, 2002). https://doi.org/10.1111/1540-6261.00493
- Found by: openalex (`doi:10.1111/1540-6261.00493`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the probability of informed trading, which is estimated from each stock's daily counts of buyer- and seller-initiated trades built from transaction and quote data. Daily closing prices cannot reproduce it, even approximately.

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
      `python -m pipeline review pin-easley-2002 --match yes` (or `--match no --note "..."`)
