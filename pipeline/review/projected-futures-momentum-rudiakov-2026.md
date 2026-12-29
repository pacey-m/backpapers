# Projected-Allocation Momentum Applied to Futures (Our Extension) (`projected-futures-momentum-rudiakov-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: One Rebalance, Twenty Signals (Eitan Rudiakov, 2026). https://doi.org/10.5281/zenodo.25719511
- Found by: openalex (`doi:10.5281/zenodo.25719511#projected-allocation-momentum-across-futures`); text used: full text (https://zenodo.org/records/25719512/files/Quantpedia-Paper.pdf), read in memory, references and proofs removed (1,845 characters)
- One of several strategies in this paper: Projected-allocation momentum across futures: The same rule applied to futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F): long the top three by 126-session return, blended over the last twenty selections with the projected weights and traded every twentieth session.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right that the paper has no futures test, so the entry is now labelled as our own extension with low confidence. The assigned futures version uses only daily settlement prices and holds different markets from the sector ETF entry, which already covers the paper's own rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 04, p. 5, Data and timeline (the paper's universe, which we replace)); our own choice: The whole futures universe is our choice. The paper uses nine sector ETFs and tests no futures.
- Rule 2: found in the paper (Section 12, p. 13; Section 01, p. 2); our own choice: Applying this signal to futures returns is our extension.
- Rule 3: found in the paper (Section 12, p. 13)
- Rule 4: found in the paper (Section 04, p. 5)
- Rule 5: found in the paper (Section 02, p. 3, equation (2))
- Rule 6: found in the paper (Section 04, p. 5, Trading instructions)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry presents cross-asset futures momentum as a side strategy of the paper, but the paper has no futures test. Its extra panels use French industry portfolios and seven ETFs. The main rule is computable: rank XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, hold the top three with projected weights.

## Notes from extraction to coding
Schedule: let n(d) be the number of NYSE sessions from 2005-01-03 (n = 0) to decision date d. Trade only if (n(d) + 1) % 20 == 0, because the next session is then an execution session. Otherwise return no change.

Compute n(d) with np.busday_count('2005-01-03', d, holidays=...), independent of the price window, which holds only about 700 sessions. Build the holiday list with numpy, pandas and math only:
- New Year's Day: a Sunday holiday moves to Monday; a Saturday one is not observed.
- MLK Day, Presidents' Day, Good Friday, Memorial Day, Labor Day and Thanksgiving.
- Juneteenth from 2022, Independence Day and Christmas, each observed on the nearest weekday.
- Special closures: 2007-01-02, 2012-10-29, 2012-10-30, 2018-12-05 and 2025-01-09.

Baskets: on decision date d (the last row), for j = 0..19 use r = P[-1-j] / P[-127-j] - 1. Here j = 0 is a(t), with t the next session. This needs at least 146 rows; hold nothing until that many exist. Forward-fill isolated missing closes before computing returns (our choice).

Ties: sort by (-return, ticker). Do not renormalise or scale the weights. Before the first execution date in the backtest, the portfolio stays in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review projected-futures-momentum-rudiakov-2026 --match yes` (or `--match no --note "..."`)
