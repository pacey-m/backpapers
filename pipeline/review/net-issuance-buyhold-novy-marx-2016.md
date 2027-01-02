# Net Stock Issuance Long-Short with 10%/20% Buy/Hold Spread (`net-issuance-buyhold-novy-marx-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Taxonomy of Anomalies and Their Trading Costs (Robert Novy‐Marx, Mihail Velikov, 2016). https://doi.org/10.1093/rfs/hhv063
- Found by: openalex (`doi:10.1093/rfs/hhv063#net-stock-issuance-with-10-20-buy-hold-spread`); text used: full text (https://www.nber.org/papers/w20721.pdf), read in memory, references and proofs removed (4,460 characters)
- One of several strategies in this paper: Net stock issuance with 10%/20% buy/hold spread: Monthly long-short, value-weighted spread on the year-over-year change in split-adjusted shares outstanding, long low issuers and short high issuers; enter at the extreme 10% and hold until leaving the extreme 20%.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests monthly net stock issuance as a value-weighted decile long-short with a 10%/20% buy/hold rule (Table 8, Panel A). It can be rebuilt on point-in-time S&P 500 members from filed share counts, with splits inferred from the share series.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio, annual return or volatility is given for this strategy. Table 8, Panel A (Net Issuance, 10%/20% rule) reports only monthly returns and t-statistics.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix A.1); our own choice: S&P 500 members instead of all domestic common shares
- Rule 2: found in the paper (Appendix A.1.2, Net Issuance (M)); our own choice: window for matching the year-earlier quarter; use of the filed `shares` item
- Rule 3: found in the paper (Appendix A.1.2, Net Issuance (M)); our own choice: inferring splits from share-count jumps, the factor list, the 3% tolerance and the data-error bounds
- Rule 4: found in the paper (Appendix A.1); our own choice: 200-day staleness limit; SEC filing date as report date
- Rule 5: found in the paper (Appendix A.1); our own choice: breakpoints from S&P 500 members
- Rule 6: found in the paper (Section 5.3); our own choice: reading low issuance as the long side, following the cited anomaly
- Rule 7: found in the paper (Table 2 note); our own choice: one dollar per side and monthly reweighting by current market value
- Rule 8: found in the paper (Table 2, Panel B); our own choice: execution at the next session's close

## Notes from extraction to coding
Use the current sign of each held position to decide between the entry threshold (10th/90th percentile) and the hold threshold (20th/80th). On the first decision there are no positions, so only the entry thresholds apply. A held long that now meets the short entry condition is closed and shorted, and the reverse for shorts. Order quarters by period end. If the fiscal fourth quarter appears only in the annual records, merge the annual period-end share counts into the quarterly series, without duplicate period ends, before matching and split detection. Skip missing intermediate quarters by taking the ratio between adjacent available counts. Test split factors by |ratio/k - 1| <= 0.03 and use the nearest matching k. Percentiles use numpy's default linear interpolation over eligible members.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review net-issuance-buyhold-novy-marx-2016 --match yes` (or `--match no --note "..."`)
