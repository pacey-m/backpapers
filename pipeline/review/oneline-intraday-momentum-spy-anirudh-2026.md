# One-Line Intraday Momentum with Late Flat Exit (SPY proxy) (`oneline-intraday-momentum-spy-anirudh-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: A one-line momentum rule as the benchmark for intelligent intraday trading systems: evidence from NIFTY 50 (K Sai Anirudh, 2026). https://doi.org/10.2139/ssrn.7727020
- Found by: ssrn (`doi:10.2139/ssrn.7727020`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a simple rule: follow the sign of the last short-horizon move and hold to a late flat exit. That can be tested on intraday SPY bars as a proxy for NIFTY 50.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Bars are labelled by their end time. Make sure the 14:30 decision uses only bars completed by then. The 15:30 flatten overrides any signal. Treat a missing bar as no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review oneline-intraday-momentum-spy-anirudh-2026 --match yes` (or `--match no --note "..."`)
