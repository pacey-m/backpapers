# Conditional-Beta-Neutral Momentum on S&P 500 Stocks (`beta-neutral-momentum-hollstein-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Conditional Capital Asset Pricing Model Revisited: Evidence from High-Frequency Betas (Fabian Hollstein, Marcel Prokopczuk, Chardin Wese Simen, 2020). https://doi.org/10.1287/mnsc.2019.3317
- Found by: openalex (`doi:10.1287/mnsc.2019.3317`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says conditional (time-varying) betas explain the size, value and momentum anomalies. The most directly tradable piece is the momentum anomaly, which I test as a long-short S&P 500 stock portfolio neutralised with a rolling daily beta estimate against SPY. High-frequency betas cannot be built from this engine's daily data for index members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute daily simple returns from adjusted closes. Align SPY with the stock columns by date. Drop stocks with NaNs in the 252-session window. If the beta hedge would push the sum of absolute weights above 2, scale it down. Trade only at month-end sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-neutral-momentum-hollstein-2020 --match yes` (or `--match no --note "..."`)
