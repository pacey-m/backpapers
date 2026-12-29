# Distance-Method Pairs Trading in Individual Stocks (`distance-pairs-sp500-bowen-2014`)

- Outcome: **failed** on 2026-12-29 (AI-generated, unverified)
- Paper: Pairs trading in the UK equity market: risk and return (David A. Bowen, Mark C. Hutchinson, 2016). https://doi.org/10.1080/1351847x.2014.953698
- Found by: openalex (`doi:10.1080/1351847x.2014.953698`); text used: full text (https://cora.ucc.ie/bitstreams/ce8e3fa6-8510-40e5-a212-147c8e54e057/download), read in memory, references and proofs removed (6,410 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's distance-method pairs strategy needs only daily total-return prices. It can be tested on point-in-time S&P 500 members in place of the FTSE All-Share constituents.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.24, annual return: 0.0624, annual vol: 0.0502
- Where: Top 5 pairs, committed capital, UK 1980-2012. Sharpe from Table 4 Panel A; mean and standard deviation from Table 2 Panel A (Top 5 TC, CC column), net of the one-day-delay cost.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data); our own choice: S&P 500 instead of FTSE All-Share; complete-history filter and exact window ends
- Rule 2: found in the paper (Section 2.1, Formation period)
- Rule 3: found in the paper (Section 2.1, Formation period)
- Rule 4: found in the paper (Section 2.1, Formation period); our own choice: choice of top 5; counting mirrored pairs once; allowing a stock in several pairs
- Rule 5: found in the paper (Section 2.2, Trading period)
- Rule 6: found in the paper (Section 2.2, Trading period); our own choice: restarting normalised prices at the formation-date close
- Rule 7: found in the paper (Section 2.2, Trading period); our own choice: convergence defined as the spread reaching zero or changing sign
- Rule 8: found in the paper (Section 2.2, Trading period); our own choice: closing a pair whose stock leaves the data
- Rule 9: found in the paper (Section 2.3, Returns calculation)
- Rule 10: found in the paper (Section 2.4, Transaction costs); our own choice: sending new weights only on days with an opening or closing

## Notes from extraction to coding
Pair selection must use the membership and columns as of each formation date and then stay fixed. Do not re-select past sets from today's member columns. Keep the last six sets (pair names, sigma, formation date, open/closed state and opening sign) in the strategy's state.

If the engine gives no history before the first decision date, or state is empty at the start, rebuild the sets for the previous six month-ends from the price window and replay their daily open/close states up to the current date. This first rebuild can only use the columns available then.

The formation-date close is the base (value 1) for the trading-period spread. The first trading signal is the first session after the formation date.

On a month-end, first expire the set formed six months earlier, update the other sets, then form the new set, which cannot trade until the next session.

Compute all pairwise sums of squared differences with numpy matrix algebra (||x||^2 + ||y||^2 - 2x·y). Break ties by ticker name. Use the sample standard deviation (ddof=1).

Also send new weights when a netted position changes because a pair was force-closed. Share classes of the same company (for example GOOG/GOOGL) are allowed to pair.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review distance-pairs-sp500-bowen-2014 --match yes` (or `--match no --note "..."`)
