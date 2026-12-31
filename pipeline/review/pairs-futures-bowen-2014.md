# Distance Pairs Trading across Futures Markets (`pairs-futures-bowen-2014`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Pairs trading in the UK equity market: risk and return (David A. Bowen, Mark C. Hutchinson, 2014). https://doi.org/10.1080/1351847x.2014.953698
- Found by: openalex (`doi:10.1080/1351847x.2014.953698#distance-pairs-trading-across-futures`); text used: full text (https://cora.ucc.ie/bitstreams/ce8e3fa6-8510-40e5-a212-147c8e54e057/download), read in memory, references and proofs removed (6,410 characters)
- One of several strategies in this paper: Distance pairs trading across futures: The same 12-month formation, 6-month trading, 2-standard-deviation distance rule applied to the closest-matched pairs among equity-index, Treasury, energy, metal, grain, livestock and currency futures (ES=F, NQ=F, ZF=F, ZN=F, CL=F, BZ=F, GC=F, SI=F, ZC=F, ZW=F, KE=F, ZS=F, LE=F, GF=F, 6E=F, 6S=F and others), checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies UK stocks only, but it defines its distance pairs-trading rule in full. That rule can be applied unchanged to futures markets using daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.24, annual return: 0.0624, annual vol: 0.0502
- Where: UK stocks, not futures: top 5 pairs, committed capital, 1980-2012, net of the one-day-delay cost. Sharpe from Table 4, Panel A (Top 5 CC); return and volatility from Table 2, Panel A (Top 5 TC, CC).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Formation period); our own choice: The futures universe replaces the paper's FTSE All-Share stocks.
- Rule 2: found in the paper (Section 2.0, Methodology); our own choice: Requiring a complete formation history.
- Rule 3: found in the paper (Section 2.1, Formation period)
- Rule 4: found in the paper (Section 2.1, Formation period); our own choice: Using the top five; counting each unordered pair once.
- Rule 5: found in the paper (Section 2.2, Trading period); our own choice: Restarting the normalised series at the formation month-end close.
- Rule 6: found in the paper (Section 2.2, Trading period); our own choice: Convergence is defined as the difference reaching zero or changing sign.
- Rule 7: found in the paper (Section 2.2, Trading period); our own choice: Identifying the last session of the month and opening nothing on it.
- Rule 8: found in the paper (Section 2.3, Returns calculation)
- Rule 9: found in the paper (Section 2.3, Returns calculation); our own choice: Netting legs in the same market.
- Rule 10: found in the paper (Section 2.4, Transaction costs); our own choice: Leaving positions unchanged on days with no opening or closing.

## Notes from extraction to coding
Rebuild the state from the price history on every call, with no stored state. For a decision date t, the live portfolios are those formed at the six most recent month-ends before t's month. For each one, recompute the pairs from its 12-month formation window, then replay the open and close logic day by day from the first session after formation through t.

Treat t as the last session of its month if the next weekday falls in another month. A portfolio in its sixth trading month is flat on that day. If a holiday makes this test miss, the portfolio drops out on the next session anyway. A portfolio formed on t itself has no positions until the next session.

To know whether targets changed, compare the set of open (portfolio, pair, direction) positions at t with the set at the previous session, computed the same way. Return 'no change' if they are identical. On the first decision, return the full current target.

Forward-fill isolated missing closes. A market is eligible only if it has data from the start of the formation window. Break ties in the distance ranking by ticker order. The series are ratios to a base price, so negative or near-zero back-adjusted levels (for example crude oil in April 2020) should be handled by building the index from cumulative daily returns if the engine's series allows it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pairs-futures-bowen-2014 --match yes` (or `--match no --note "..."`)
