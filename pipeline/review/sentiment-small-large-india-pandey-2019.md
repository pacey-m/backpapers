# India Sentiment-Conditioned Small-minus-Large ETF Spread (`sentiment-small-large-india-pandey-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Investor sentiment and its role in asset pricing: An empirical study for India (Piyush Pandey, Sanjay Sehgal, 2019). https://doi.org/10.1016/j.iimb.2019.03.009
- Found by: openalex (`doi:10.1016/j.iimb.2019.03.009`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0970389619301594/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a sentiment-based factor in India that captures small-firm price overreaction. A loose ETF-based proxy can be tested: a sentiment-conditioned small-minus-large spread using Indian ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Percentile = fraction of historical 126-day returns (from rolling window over available history) less than or equal to the current one. Targets are returned at month-end only. SMIN has prices from 2012, so it is not a constraint.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sentiment-small-large-india-pandey-2019 --match yes` (or `--match no --note "..."`)
