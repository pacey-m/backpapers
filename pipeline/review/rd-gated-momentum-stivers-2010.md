# Dispersion-Gated Cross-Sectional Momentum (`rd-gated-momentum-stivers-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Cross-Sectional Return Dispersion and Time Variation in Value and Momentum Premiums (Chris T. Stivers, Licheng Sun, 2010). https://doi.org/10.1017/s0022109010000384
- Found by: openalex (`doi:10.1017/s0022109010000384`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says return dispersion (RD) negatively predicts the momentum premium and positively predicts the value premium. Both RD and a price-based momentum portfolio can be computed from S&P 500 member prices, so I implement the rule from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use at most ~500 sessions of history. Compute the daily cross-sectional std over stocks with non-NaN returns at each date (the membership panel changes over time; use the columns present in the window). Stocks with NaN in the momentum window are excluded. If fewer than 271 sessions of history are available, return zero weights. Weights sum to zero in the long-short case; gross is 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rd-gated-momentum-stivers-2010 --match yes` (or `--match no --note "..."`)
