# Crypto Volatility-Spike Inertia (Next-Day Continuation) (`overreaction-inertia-crypto-caporale-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Price overreactions in the cryptocurrency market (Guglielmo Maria Caporale, Alex Plastun, 2019). https://doi.org/10.1108/jes-09-2018-0310
- Found by: openalex (`doi:10.1108/jes-09-2018-0310`); text used: open-access PDF (http://bura.brunel.ac.uk/bitstream/2438/17194/3/FullText.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 'inertia' trading rule (Strategy 2) follows a day whose range is abnormally large, using the open-to-close direction. It can be run on daily bars for BTC, ETH and LTC with the intraday crypto engine.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only dollar profits (MetaTrader, Table 6): Strategy 2 on Bitcoin, 2015-2017, 155 trades, +5879 USD, 53.55% winning trades. No Sharpe ratio is given.

## Notes from extraction to coding
Build the daily OHLC from the intraday bars of each UTC day (00:00 to 24:00). The decision at 'close' uses the day that just ended. Keep the history for the 30-day statistics (at least 31 days). Target weights are set at every decision, which means positions are flat or re-set daily. Use sample std (ddof=1). Skip a coin if its history is incomplete or Low is 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 40 1Day bars needs 9 more bars before 2017-12-02 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overreaction-inertia-crypto-caporale-2019 --match yes` (or `--match no --note "..."`)
