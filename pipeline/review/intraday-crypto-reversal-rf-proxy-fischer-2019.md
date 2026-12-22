# Intraday Cross-Sectional Crypto Reversal (Random-Forest Statarb Proxy) (`intraday-crypto-reversal-rf-proxy-fischer-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Statistical Arbitrage in Cryptocurrency Markets (Thomas Günter Fischer, Christopher Krauß, Alexander Deinert, 2019). https://doi.org/10.3390/jrfm12010031
- Found by: openalex (`doi:10.3390/jrfm12010031`); text used: open-access PDF (https://www.mdpi.com/1911-8074/12/1/31/pdf?version=1550193651), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's random forest and 40-coin minute data cannot be reproduced. Its logistic-regression coefficients show the exploited signal is short-term cross-sectional reversal, which can be tested as a rule on the three coins with intraday data. Confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 2.55, annual return: 0.29, annual vol: 0.102
- Where: Table 2 panel C, random forest, top-3/flop-3, 40 coins, out-of-sample 18 Jun-7 Sep 2018, after 15 bps per half-turn costs. This is the paper's ML model, not our rule.

## Notes from extraction to coding
Use 60-minute bars. The 120-minute return is the close at the decision time versus the close 2 bars earlier. The decision at 'close' uses the 24:00 UTC bar. If any coin lacks data, hold the previous positions. Lowest score is long and highest is short; there are no ties in practice, and ties are broken alphabetically.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-crypto-reversal-rf-proxy-fischer-2019 --match yes` (or `--match no --note "..."`)
