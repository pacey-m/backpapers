# Ethereum Lead-Lag Signal for Bitcoin and Litecoin (Hourly, High-Liquidity) (`eth-lead-btc-hourly-amor-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Challenging Bitcoin's dominance: Ethereum's evolving market influence post-Berlin upgrade (Liron Amor, Koresh Galil, Offer Moshe Shapir, 2026). https://doi.org/10.1016/j.frl.2026.111114
- Found by: openalex (`doi:10.1016/j.frl.2026.111114`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract finds that lagged Ethereum returns predict Bitcoin and other large-cap coin returns at short horizons, especially when liquidity is high. That lead-lag signal can be traded with the engine's intraday Coinbase bars for BTC-USD, ETH-USD and LTC-USD. Only the abstract is available, so horizon, liquidity filter and sizing are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 60-minute bars aligned to UTC hours. At the 'close' (24:00) decision, the completed bar is 23:00-24:00. The median uses the 720 ETH bars strictly before the current one; if fewer exist, return zero weights. If the current or previous ETH bar is missing (no data), return zero weights. Volume is in base units; multiply by the bar close for dollar volume. Return explicit target weights at every decision, including zeros, so positions are closed when the signal is off.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eth-lead-btc-hourly-amor-2026 --match yes` (or `--match no --note "..."`)
