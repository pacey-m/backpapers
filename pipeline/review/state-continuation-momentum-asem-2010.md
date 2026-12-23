# Momentum Gated by Market-State Persistence (`state-continuation-momentum-asem-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Market Dynamics and Momentum Profits (Ebenezer Asem, Gloria Yuan Tian, 2010). https://doi.org/10.1017/s0022109010000542
- Found by: openalex (`doi:10.1017/s0022109010000542`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes momentum profits conditional on whether the market stays in the same UP/DOWN state. The paper's own condition uses the future holding-period state, so it cannot be traded. A tradable proxy is to run S&P 500 long-short momentum only when the market's recent state is persistent.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only stocks with full price data over the 252-session window enter the ranking. If fewer than 50 stocks qualify, return zero weights. The decile size is floor(N/10), at least 1. Weights for SPY are always 0. SPY is needed only for the state signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review state-continuation-momentum-asem-2010 --match yes` (or `--match no --note "..."`)
