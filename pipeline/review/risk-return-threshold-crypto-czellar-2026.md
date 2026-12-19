# Threshold Risk-Return Trading on Intraday Crypto (`risk-return-threshold-crypto-czellar-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Multifractal Cryptocurrencies (Veronika Czellar, Engin Iyidogan, 2026). https://doi.org/10.1080/07350015.2026.2776107
- Found by: openalex (`doi:10.1080/07350015.2026.2776107`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a threshold-based long/short rule driven by a return-to-risk ratio on 5-minute crypto data. A hourly-bar version on BTC, ETH and LTC can be implemented as a proxy, since the multifractal volatility model itself cannot be rebuilt.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute a z-score per coin at each decision time from the available hourly closes. If fewer than about 100 hours of history exist, hold nothing. Crypto costs 25 bps per unit traded, so turnover will be high.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review risk-return-threshold-crypto-czellar-2026 --match yes` (or `--match no --note "..."`)
