# Futures Absolute Momentum (12-Month Sign, Equal Risk) (`futures-abs-momentum-12m-venkataramani-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Systematic investment plans vs market-timed investments (Renuka Venkataramani, Parthajit Kayal, 2021). https://doi.org/10.1080/17520843.2021.1969086
- Found by: openalex (`doi:10.1080/17520843.2021.1969086#futures-absolute-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Futures absolute momentum: Time-series momentum on liquid futures across equity indices, Treasuries, energy, metals, grains and currencies: long if the trailing 12-month return is positive, short if negative, equal risk, monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract, the paper's absolute-momentum idea (invest only when trailing return is positive) can be extended as a time-series momentum rule on liquid futures across asset classes. It is distinct from the main NIFTY50 stock-timing entry because it trades futures long and short with risk-equalised weights.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns computed from the back-adjusted series; never price levels. If fewer than 253 sessions of history exist for a market, set its signal to 0. Compute N only over markets with valid signals and a valid volatility estimate. Zero-weight markets cost nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review futures-abs-momentum-12m-venkataramani-2021 --match yes` (or `--match no --note "..."`)
