# Dividend/Price Regression Timing of the US Stock Market (`dividend-yield-timing-purdy-2004`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Dividend Yield-based Trading Rule with Industry Data (Daryl Purdy, 2004). https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10127/etd0482.pdf
- Found by: openalex (`title:a dividend yield based trading rule with industry data`); text used: full text (https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10127/etd0482.pdf), read in memory, references and proofs removed (2,007 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a monthly timing rule that holds stocks or T-bills depending on a rolling dividend/price regression forecast. Its market-index version can be rebuilt from S&P 500 total-return and price indices; the industry version is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III, Testing Methods); our own choice: Use of S&P 500 total-return and price indices, and the first 2015 close as the base month-end.
- Rule 2: found in the paper (Section III, Testing Methods); our own choice: Deriving monthly dividends from the total-return minus price-index return.
- Rule 3: found in the paper (Section III, Testing Methods)
- Rule 4: found in the paper (Section III, trading model)
- Rule 5: found in the paper (Section III, trading model)
- Rule 6: found in the paper (Section III, trading model); our own choice: The 13-week T-bill yield divided by 12 as the next month's risk-free return.
- Rule 7: found in the paper (Section III, trading model); our own choice: SPY and BIL as the instruments.

## Notes from extraction to coding
Request the full history (all data since 2015). Build month-end series from the last available close of each calendar month up to the decision date. Prepend the first available 2015 close of ^SP500TR and ^GSPC as the December 2014 base, so the monthly returns start with January 2015 (measured from that first close). Y therefore first exists at December 2015, and the 96th pair completes at December 2023. Do not delay this by a month, because the backtest needs the full 2024-2026 span. Before 96 valid pairs exist, return zero weights. Forward-fill missing ^IRX values. ^IRX is quoted in percent. Keep slightly negative monthly dividend estimates (rounding) as they are. Signal-only tickers always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dividend-yield-timing-purdy-2004 --match yes` (or `--match no --note "..."`)
