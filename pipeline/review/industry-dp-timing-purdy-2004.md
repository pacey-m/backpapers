# Industry-by-Industry Dividend/Price Regression Timing (`industry-dp-timing-purdy-2004`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: A Dividend Yield-based Trading Rule with Industry Data (Daryl Purdy, 2004). https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10127/etd0482.pdf
- Found by: openalex (`title:a dividend yield based trading rule with industry data#industry-dividend-price-timing`); text used: full text (https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10127/etd0482.pdf), read in memory, references and proofs removed (2,007 characters)
- One of several strategies in this paper: Industry dividend/price timing: The same monthly 96-month rolling regression rule run separately on each of 12 US industry portfolios (petroleum, financials, consumer durables, basic industries, food and tobacco, construction, capital goods, transportation, utilities, textiles and trade, services, leisure), each using its own dividend/price ratio. Each holds its industry when the forecast exceeds the T-bill return and T-bills otherwise.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests the timing rule on 12 industries, but each industry's 96-month regression needs a longer dividend/price history than our free data can supply. Trading the market instead would only repeat the entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## What a second reading of the paper found
Sent back for correction before the code was written.

- This entry is meant to cover industry timing, but its rules trade only the market (SPY, ^GSPC dividend/price). Build the paper's 12 industries (e.g. S&P 500 members by industry code, value-weighted, dividends from company accounts). Fit each industry's own 96-month regression on its own dividend/price ratio, and hold that industry or T-bills. (the paper: "test the trading model on the market index as in Schwert and next on industries")

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review industry-dp-timing-purdy-2004 --match yes` (or `--match no --note "..."`)
