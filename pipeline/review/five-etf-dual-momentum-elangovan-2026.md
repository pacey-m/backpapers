# Five-ETF Dual-Momentum Rotation (`five-etf-dual-momentum-elangovan-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Predictable but Not Tradeable: A Pre-Registered Test of Retail Trading Strategies on US Stocks, Futures and Options, 2016–2026 (Shanmugam Elangovan, 2026). https://doi.org/10.5281/zenodo.25451118
- Found by: openalex (`doi:10.5281/zenodo.25451118`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The one strategy it describes in enough detail to test is the five-ETF dual-momentum rotation that passed the paper's checks, so I implemented it with standard choices and flagged every assumption. The other retail strategies are named only as a group and are not individually specified.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes from the daily history; 12-month return = close_t / close_{t-12 months} - 1. Skip the decision (all cash) if any ETF lacks 13 month-ends of history. Ties: choose the first ticker in the listed order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review five-etf-dual-momentum-elangovan-2026 --match yes` (or `--match no --note "..."`)
