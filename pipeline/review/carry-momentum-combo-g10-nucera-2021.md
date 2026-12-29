# G10 Currency Carry and Momentum Combined Slope Portfolio (`carry-momentum-combo-g10-nucera-2021`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2021). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhad049/50513543/hhad049.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It identifies tradable carry and momentum slope factors (plus a dollar factor) in a large currency cross-section, so I implemented a long-short G10 currency strategy that combines carry and momentum ranks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The pair interest-rate difference is base minus quote. Convert to a per-currency carry versus USD (no sign change for c_USD pairs, flip the sign for USD_c pairs). Skip a rebalance if fewer than 64 weekdays of history are available. Break ties in combined score by carry rank.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-combo-g10-nucera-2021 --match yes` (or `--match no --note "..."`)
