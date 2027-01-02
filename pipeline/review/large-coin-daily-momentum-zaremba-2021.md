# One-Day Momentum in the Largest Cryptocurrencies (`large-coin-daily-momentum-zaremba-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets (Adam Zaremba, Mehmet Hüseyin Bilgin, Huaigang Long, Aleksander R. Mercik, Jan Jakub Szczygielski, 2021). https://doi.org/10.1016/j.irfa.2021.101908
- Found by: openalex (`doi:10.1016/j.irfa.2021.101908#daily-momentum-in-the-largest-most-liquid-cryptocurrencies`); text used: full text (https://earsiv.medeniyet.edu.tr/server/api/core/bitstreams/3e37aa89-3fde-4d77-9ec8-605e846962e6/content), read in memory, references and proofs removed (12,739 characters)
- One of several strategies in this paper: Daily momentum in the largest, most liquid cryptocurrencies: Each day, among only the top 2% of coins by market value (or by Amihud liquidity), sort on the previous day's return into quintiles, buy the highest and short the lowest for one day (Tables 7 and 8, Panel B). This runs opposite to the main reversal entry and is the authors' result for the kind of large coins our data covers; rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form and test a long-short daily momentum portfolio in the most liquid coins, and its signal needs only daily prices. A one-day effect needs the trade at the signal day's close, which our data allow only for BTC, ETH and LTC, so this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.2, discussion of Table 8); our own choice: The fixed list of BTC, ETH and LTC in place of the daily 2% liquidity screen.
- Rule 2: found in the paper (Section 3, Data and variables, Eq. (1))
- Rule 3: found in the paper (Section 5.2, discussion of Table 8); our own choice: One coin long and one short out of three instead of fifths.
- Rule 4: found in the paper (Table 8 note)
- Rule 5: found in the paper (Section 4.2, Portfolio sorts); our own choice: Going to cash when a price is missing.

## Notes from extraction to coding
Intraday strategy on the 24/7 crypto calendar with one bar per day and a single decision time, "close" (24:00 UTC); the order fills at the start of the next day. The signal is the log return between the last two daily closes, including the day just ending. Require both closes to be present and positive for all three coins, otherwise return zero weights. Return the full target weights at every decision, not 'no change', so the legs are reset to +1 and -1 each day. Exact ties are practically impossible; break them by the universe order (BTC, ETH, LTC) with a stable sort so the result is deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review large-coin-daily-momentum-zaremba-2021 --match yes` (or `--match no --note "..."`)
