# Crypto Cross-Sectional Low-Volatility Long-Short (`crypto-lowvol-ls-liu-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: What Funding Does to Crypto Factor Returns: Evidence from Perpetual Futures (CHAKSAN LIU, 2026). https://doi.org/10.2139/ssrn.7736138
- Found by: ssrn (`doi:10.2139/ssrn.7736138`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's core tradable factor, a cross-sectional low-volatility long-short portfolio on liquid crypto contracts, can be computed from daily crypto spot prices. The paper's specific contribution, the funding-rate and liquidation decomposition of perpetual futures, cannot be reproduced, so only the spot-price leg is tested, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the crypto calendar, where every UTC day is a session. Weekly rebalance uses the engine's last session of each week. Drop coins that have NaN closes within the 31-day window before ranking. Ties in volatility are broken by the order of tickers in the universe. Use k = floor(n/3); with all 17 coins eligible, k = 5. Return zero weights for all tickers when fewer than 3 coins are eligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-lowvol-ls-liu-2026 --match yes` (or `--match no --note "..."`)
