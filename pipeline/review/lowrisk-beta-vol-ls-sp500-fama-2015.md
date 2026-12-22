# Low Beta and Low Volatility Long-Short (S&P 500) (`lowrisk-beta-vol-ls-sp500-fama-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Dissecting Anomalies with a Five-Factor Model (Eugene F. Fama, Kenneth R. French, 2015). https://doi.org/10.1093/rfs/hhv043
- Found by: openalex (`doi:10.1093/rfs/hhv043`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's price-based anomalies (low beta, low volatility) can be tested as a long-short on point-in-time S&P 500 members. The profitability, investment and repurchase/issuance sorts need accounting data and are left out. Only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing data in the 252-day window. Use the last 253 closes to get 252 returns. SPY is signal-only and must always have weight 0. On the first month-end with less than 252 sessions of history, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowrisk-beta-vol-ls-sp500-fama-2015 --match yes` (or `--match no --note "..."`)
