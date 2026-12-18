# Short-Term 3-Month Time-Series Momentum on Treasury and Commodity Futures (`short-tsmom-bond-commodity-futures-zakamulin-2022`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Time series momentum in the US stock market: Empirical evidence and theoretical analysis (Valeriy Zakamulin, Javier Giner, 2022). https://doi.org/10.1016/j.irfa.2022.102173
- Found by: openalex (`doi:10.1016/j.irfa.2022.102173#short-term-tsmom-on-treasury-and-commodity-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1057521922001363/pdf)
- One of several strategies in this paper: Short-term TSMOM on Treasury and commodity futures: Go long or short ZN=F, ZB=F, GC=F, CL=F and HG=F (equal weight, 1/5 of NAV each) according to the sign of the trailing 3-month return, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's short-term time-series momentum rule can be applied to Treasury and commodity futures, which gives a distinct multi-asset test from the equity-index entries already in the library. The abstract does not state the lookback, so the 3-month window comes from the assignment.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns from the back-adjusted series, not price levels. Skip a market with insufficient history on the first decision date. Weights are +/-0.20 each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review short-tsmom-bond-commodity-futures-zakamulin-2022 --match yes` (or `--match no --note "..."`)
