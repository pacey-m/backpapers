# First Retest of Fresh Supply-Demand Zones in Crypto (`zone-retest-clock-krol-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583#supply-demand-zone-first-return-trades-with-a-zone-clock-ten`); text used: full text (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory, references and proofs removed (1,648 characters)
- One of several strategies in this paper: Supply-demand zone first-return trades with a zone clock (ten coins): On daily bars of ten cryptocurrencies, place a limit entry at the first return to a zone made of one to five small candles followed by an explosive candle, only within 50 bars of the zone's birth. The stop is 33% of zone height beyond the far edge, and the target is 4R with the higher-timeframe trend or 2R against it, with a move to break-even.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests this zone strategy (variant B1 on daily bars), and hourly checks on intraday crypto data come much closer to its limit entry, stop and target than daily closes. This covers only three of its ten coins and several definitions are missing, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Data and methods, 'Data'); our own choice: Only BTC, ETH and LTC; Coinbase USD bars; hourly checks
- Rule 2: found in the paper (Section 3, From SL laws to trading rules); our own choice: Simple average for ATR, ending the day before the explosive candle
- Rule 3: found in the paper (Section 4, 'Strategies'); our own choice: Definition of a small candle, zone edges from base high and low, direction from the explosive candle
- Rule 4: found in the paper (Table 2, 'Clock of a structure' (B1)); our own choice: A return means an hourly low or high reaching the near edge; zone used once
- Rule 5: found in the paper (Section 4, 'Strategies'); our own choice: Order at the end of the hour instead of a resting limit; skipping trades already past stop or target
- Rule 6: found in the paper (Section 4, 'Strategies'); our own choice: Higher-timeframe trend defined as weekly close against its 20-week average
- Rule 7: found in the paper (Section 4, 'Strategies'); our own choice: Break-even trigger at 1R; hourly checks; no time exit
- Rule 8: found in the paper (Section 4, 'Costs and accounting'); our own choice: One position per coin, same-hour tie rule, gross cap scaling

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade nine coins and drop SOL, but the paper's zone tests use ten coins including SOL. The data do not force this: SOL-USD starts in 2020, leaving well over three years of backtest. Add SOL-USD to the universe and instruments. (the paper: "DOGE, SOL and TRX against USDT.")

## Notes from extraction to coding
Use 60-minute bars with decision times "01:00" through "23:00" and "close". Aggregate them into UTC daily bars for zones, ATR14 and weekly closes. Only completed days form zones, and only completed Monday-to-Sunday weeks enter the trend.

About 200 days of history is enough for zone age (at most 50 days), ATR14, up to 5 base candles and 20 weekly closes. It must also cover the age of any open position, because its zone has to be rebuilt.

True range = max(high - low, |high - previous close|, |low - previous close|). A small candle is judged by high - low against the ATR14 of the explosive day (days t-14..t-1). Skip zones with H <= 0 and candles with zero range.

The first return is searched from 00:00 UTC of the day after birth. Age = UTC date of the return bar minus birth date, from 1 to 50 days. A 'close' decision belongs to the day that is ending, but its fill, and so the engine's entry date, may fall on the next day.

For an open position, rebuild its zone from the entry date (including the last hour of the previous day). Take the earliest hour with a qualifying first return in the direction of the held weight, and within that hour the most recently born zone. Evaluate the trend as of that hour. E is the engine's entry price.

Check break-even and exits only on bars after the entry fill. The moved stop applies from the bar after the trigger bar. A stop and a target hit in the same bar both mean exit.

Return 'no change' when no coin has an entry or exit. When something changes, give every open position its originally sized weight (0.01 * L / |L - S|), then apply the gross cap of 2 to the whole vector. Skip a coin in any hour where its data is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review zone-retest-clock-krol-2026 --match yes` (or `--match no --note "..."`)
