# Return-Chasing ETF Flow Momentum (Sector ETF Long-Short) (`etf-flow-chasing-momentum-clifford-2014`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: What Drives ETF Flows? (Christopher P. Clifford, Jon A. Fulkerson, Bradford D. Jordan, 2014). https://doi.org/10.1111/fire.12049
- Found by: openalex (`doi:10.1111/fire.12049`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper (abstract only) shows ETF investors chase past returns. The tradable implication is a cross-sectional trend in ETFs driven by flow pressure, which can be tested with sector ETF prices as a loose proxy. Flows themselves are not observable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes from the available history; when fewer than 13 month-ends exist, return zero weights. The ranking has ties only in rare cases; break them by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review etf-flow-chasing-momentum-clifford-2014 --match yes` (or `--match no --note "..."`)
