# G10 Currency Carry Sorted on Short-Term Interest Rates (`g10-carry-lustig-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Nominal Exchange Rate Stationarity and Long-Term Bond Returns (Andreas Stathopoulos, Adrien Verdelhan, Hanno N. Lustig, 2019). https://red-files-public.s3.amazonaws.com/meetpapers/2017/paper_1633.pdf
- Found by: openalex (`title:nominal exchange rate stationarity and long term bond returns`); text used: open-access PDF (https://red-files-public.s3.amazonaws.com/meetpapers/2017/paper_1633.pdf), read in memory, references and proofs removed (8,880 characters), cut to the first 200,000 of 225,173 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's short-maturity result, a carry trade that sorts G10 currencies by short-term interest rates, can be tested directly on daily currency pairs and their rates. Its long-bond comparison and yield-slope sorts need foreign government yields or bond returns, which the engine does not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.49, annual return: 0.0351, annual vol: 0.0722
- Where: Online Appendix Table 3, Panel A (12/1950-12/2012), 1-month horizon, column 3-1, currency excess return (rxFX) of the interest-rate-sorted G10 portfolios. Gross log returns. The post-1971 panel of the same table gives a Sharpe ratio of 0.41.

## Notes from extraction to coding
Sign convention: the rate difference for a pair is assumed to be base-currency rate minus quote-currency rate (what a long position earns). Check this against the engine, and flip the sign for USD_XXX pairs so all nine are foreign minus USD. Six weights of 1/3 must not exceed the gross limit of 2 through floating-point error; shave by a negligible factor if needed. Trade on the first month-end where rates are available. No price lookback is required.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-carry-lustig-2019 --match yes` (or `--match no --note "..."`)
