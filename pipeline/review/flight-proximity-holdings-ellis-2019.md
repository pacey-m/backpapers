# Fund Investments in Firms Made Closer by New Direct Flights (`flight-proximity-holdings-ellis-2019`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: The Causal Effects of Proximity on Investment: Evidence from Flight Introductions (Jesse A. Ellis, Leonardo Madureira, Shane Underwood, 2019). https://doi.org/10.1017/s0022109019000565
- Found by: openalex (`doi:10.1017/s0022109019000565`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal needs mutual fund holdings and the dates of new direct flight routes between fund and firm locations. No free daily price series can approximate either one. The only fix needed is the rebalance field, which must be one of D/W/M/I.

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
      `python -m pipeline review flight-proximity-holdings-ellis-2019 --match yes` (or `--match no --note "..."`)
