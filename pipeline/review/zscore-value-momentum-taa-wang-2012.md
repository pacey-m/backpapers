# Z-score Value and Momentum Tactical Asset Allocation (`zscore-value-momentum-taa-wang-2012`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Using a Z-score Approach to Combine Value andMomentum in Tactical Asset Allocation (Peng Wang, Larry Kochard, 2012). https://doi.org/10.3905/jwm.2012.15.1.052
- Found by: openalex (`doi:10.3905/jwm.2012.15.1.052`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a TAA model combining a Z-scored value (yield) signal with momentum across asset classes. Both can be approximated with free ETF prices, using a price-based value proxy since yield data is not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip decisions until at least 500 sessions of history are available. Use sample std (ddof=1) for the cross-sectional Z-scores; if the std is 0, set the Z-scores to 0. Weights are zero for the non-selected ETFs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review zscore-value-momentum-taa-wang-2012 --match yes` (or `--match no --note "..."`)
