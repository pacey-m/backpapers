# MACD Signal-Line Crossover Long-Short on Major Cryptocurrencies (`macd-ls-crypto-tharavanij-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Performance of technical trading rules: evidence from Southeast Asian stock markets (Piyapas Tharavanij, Vasan Siraprapasiri, Kittichai Rajchamaha, 2015). https://doi.org/10.1186/s40064-015-1334-7
- Found by: openalex (`doi:10.1186/s40064-015-1334-7#macd-long-short-on-crypto`); text used: open-access PDF (https://springerplus.springeropen.com/counter/pdf/10.1186/s40064-015-1334-7), read in memory
- One of several strategies in this paper: MACD long-short on crypto: Apply the 12/26/9 MACD signal-line crossover to BTC-USD, ETH-USD and LTC-USD, going long or short with equal weights, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's MACD signal-line crossover (12/26/9) uses only closing prices, so it can be applied long-short to BTC, ETH and LTC on the crypto calendar. This is a different market from the main entry and from the existing futures and ETF MACD entries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the EMAs recursively over the whole available history window (about 700 days) for stable values. The state is simply the sign of the histogram. If the histogram is exactly 0, keep the previous state. ETH-USD history starts 2017-11-09, so warm-up is fine for 2018 start.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review macd-ls-crypto-tharavanij-2015 --match yes` (or `--match no --note "..."`)
