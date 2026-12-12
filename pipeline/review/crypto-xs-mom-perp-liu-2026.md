# Weekly Cross-Sectional Crypto Momentum (Perpetual-Universe Proxy) (`crypto-xs-mom-perp-liu-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: What Funding Does to Crypto Factor Returns: Evidence from Perpetual Futures (CHAKSAN LIU, 2026). https://doi.org/10.2139/ssrn.7736138
- Found by: ssrn (`doi:10.2139/ssrn.7736138#crypto-cross-sectional-momentum-perpetuals`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto cross-sectional momentum (perpetuals): Each week, go long the crypto contracts with the highest past returns and short those with the lowest, equal-weighted. The paper notes that this long leg receives the funding paid by the low-volatility short leg. Implementable on spot crypto pairs.
- Model: claude-opus-5-5
- Decision: replicate. Cross-sectional crypto momentum needs only daily prices and can be built on spot crypto pairs. It uses a different signal from the paper's main low-volatility long-short entry. Only the abstract is available, so the lookback, the size of each leg and the universe are standard assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Several coins' Yahoo histories start on 2017-11-09, so for the first weeks of the backtest fewer coins may be eligible. Apply the minimum of 8 eligible coins. Treat a coin as eligible only if it has a non-NaN close at t, at t-28 and at every day in between. If two coins have the same return, rank them by ticker alphabetically so the result is deterministic. BTC-USD, LTC-USD and the rest are on the 365-day calendar, so 28 sessions equal 28 calendar days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-xs-mom-perp-liu-2026 --match yes` (or `--match no --note "..."`)
