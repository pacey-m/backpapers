# Avoid the Winners: Country ETFs Against Last Year's Leaders (`country-etf-losers-veksler-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Avoid the Winners? Momentum and Reversal Among Single-Market Equity ETFs (Vitaly Veksler, Saiteja Puppala, Eugene Pinsky, 2026). https://doi.org/10.3390/ijfs14120345
- Found by: openalex (`doi:10.3390/ijfs14120345`); text used: full text (https://www.mdpi.com/2227-7072/14/12/345/pdf), read in memory, references and proofs removed (20,850 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper ranks fifteen US-listed country ETFs on past returns and measures its Winners portfolio against the equal-weighted basket of the same funds, and all of it can be rebuilt from daily prices. The full text tests no commodity futures, so the existing commodity-futures side entry has no basis in this paper and should be checked.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.22, annual return: 0.013, annual vol: None
- Where: Table 30, Panel C, Annual row (p. 40): the unmanaged Winners minus equal-weighted spread has an information ratio of -0.22 and an annualised mean of -1.3%. Signs are reversed here because we hold the opposite side. 2013-2025, before costs; the return is an arithmetic annualised mean, not a compound return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 12)
- Rule 2: found in the paper (Section 3.2, p. 14); our own choice: using the annual version among the five frequencies the paper tests
- Rule 3: found in the paper (Section 3.2, p. 14); our own choice: alphabetical tie-break
- Rule 4: found in the paper (Section 3.3, p. 15)
- Rule 5: found in the paper (Table 30 notes, Panel C, p. 40); our own choice: holding the benchmark-minus-Winners side of the difference as one netted, unscaled position
- Rule 6: found in the paper (Section 3.2, p. 14)

## Notes from extraction to coding
Rebalance is M. Take each calendar year's closing price as the last available row of that year in the history. On a December call, rank on this year's close over last year's close and return the new netted weights. On other month-ends return 'no change'. If no position exists yet (first call of the backtest, outside December), use the ranking from the most recently completed calendar year, comparing the last closes of the two latest completed Decembers, so that 2018 is invested from the start. Netted weight per ETF = 1/15 - (1/5 if it is a Winner else 0). Do not re-normalise the weights. If any ETF lacks either year-end close, wait without a position until all fifteen have both (this should not happen with data from 2015).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-etf-losers-veksler-2026 --match yes` (or `--match no --note "..."`)
