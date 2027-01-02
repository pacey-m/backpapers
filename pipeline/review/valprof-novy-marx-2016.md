# Value plus Gross Profitability (ValProf) Long-Short (`valprof-novy-marx-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Taxonomy of Anomalies and Their Trading Costs (Robert Novy‐Marx, Mihail Velikov, 2016). https://doi.org/10.1093/rfs/hhv063
- Found by: openalex (`doi:10.1093/rfs/hhv063#value-plus-gross-profitability-valprof`); text used: full text (https://www.nber.org/papers/w20721.pdf), read in memory, references and proofs removed (4,460 characters)
- One of several strategies in this paper: Value plus gross profitability (ValProf): Long-short, value-weighted decile spread on S&P 500 members, sorted on the sum of each firm's ranks on book-to-market and gross profits over total assets, using annual accounts and rebalanced annually.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines ValProf in full (the sum of book-to-market and gross-profitability ranks, a value-weighted long-short decile spread, rebalanced annually) and reports its returns. It can be computed from company accounts for S&P 500 members, with that smaller universe as the main change.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix A.1.1, Gross Profitability); our own choice: Applying the financial-firm exclusion to the combined ValProf sort.
- Rule 2: found in the paper (Appendix A.1); our own choice: Forming the first portfolio mid-cycle from the previous June.
- Rule 3: found in the paper (Appendix A.1.1, Value); our own choice: Zero for missing deferred tax or preferred, subtraction of the reported preferred item, and exclusion of non-positive book equity.
- Rule 4: found in the paper (Appendix A.1.1, Gross Profitability); our own choice: The revenue minus cogs fallback and dropping firms with missing data.
- Rule 5: found in the paper (Appendix A.1.1, ValProf); our own choice: Ascending rank direction is implied rather than spelled out.
- Rule 6: found in the paper (Table 2 caption / Appendix A.1); our own choice: S&P 500 breakpoints instead of NYSE breakpoints.
- Rule 7: found in the paper (Appendix A.1.1, ValProf); our own choice: Value weights set at the end of June and left to drift.

## Notes from extraction to coding
Formation date F is the last session of the most recent June at or before the decision date. On a June month-end, return new target weights. On other month-ends, return 'no change' if positions are held; if none are held, build the portfolio for the latest F.

Fiscal year: pick the annual record whose period end falls in calendar year year(F)-1 (if two do, the later one). Use only records filed on or before F.

December market value: if only the decision-date market value is given, use ME_dec = ME_now * P(last session of December year(F)-1) / P(now). Estimate ME at F for the weights the same way. Drop stocks with no price at either date. In the mid-cycle first formation, use F-date values for the weights, not current ones.

Ranks: use average ranks for ties within each signal. For the deciles, rank the sum, break ties by ticker, and take floor(N/10) names on each side.

Dual share classes of one company can be kept as separate securities, each with its own market value. If the market value given is company-wide, keep only one of the tickers.

Members that later leave the index are kept until the next formation as long as they have prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review valprof-novy-marx-2016 --match yes` (or `--match no --note "..."`)
