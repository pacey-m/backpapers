# Country Composite Momentum Long-Short (`country-mom-skip-january-zaremba-2015`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The January seasonality and the performance of country-level value and momentum strategies (Adam Zaremba, 2015). https://doi.org/10.12775/cjfa.2015.024
- Found by: openalex (`doi:10.12775/cjfa.2015.024`); text used: full text (https://apcz.umk.pl/czasopisma/index.php/CJFA/article/download/CJFA.2015.024/7414), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form and report a monthly long-short composite momentum portfolio of country equity indices, which can be computed from prices of US-listed country ETFs. The January and December results are only a breakdown of its returns, and no portfolio that sits out January is tested, so that filter is removed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.51, annual return: None, annual vol: None
- Where: Table 1, p. 203, CompMom, net returns approach (after dividend taxes, closest to ETF returns): annualised SR 0.51; the gross approach gives 0.58. Sample 1995-2015, 78 markets, before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data and Methods, p. 200)
- Rule 2: found in the paper (Data and Methods, p. 200); our own choice: The exact endpoints (months t-12 to t-2) follow the cited Fama-French definition.
- Rule 3: found in the paper (Data and Methods, p. 200); our own choice: The window of months t-12 to t-7 is not stated in this paper; it is taken from the cited Novy-Marx definition.
- Rule 4: found in the paper (Data and Methods, p. 200); our own choice: Inclusion of ties at the breakpoints.
- Rule 5: found in the paper (Data and Methods, p. 200)

## Notes from extraction to coding
Month-end closes are the last close of each calendar month in the history. The decision date is itself a month-end (P0). Both signals need P12, so an ETF is eligible for both only if it has valid closes at P12, P6, P1 and P0; skip any ETF with a missing value, including one with no current price. Use np.percentile with default linear interpolation on the eligible signals. Top group is signal >= p80, bottom group is signal <= p20. If fewer than 10 ETFs are eligible, return all zeros. Gross exposure is at most 2; do not rescale after averaging the two portfolios, since offsetting positions may net out. All ETFs are traded, and SPY is an ordinary member of the ranking.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-mom-skip-january-zaremba-2015 --match yes` (or `--match no --note "..."`)
