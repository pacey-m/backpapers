# Falling Implied Volatility Timing on Gold and Oil (`ivtiming-goldoil-vanappel-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Determining safe retirement withdrawal rates using forward-looking distributions (Vaughan Van Appel, Eben Maré, 2022). https://doi.org/10.17159/sajs.2022/11933
- Found by: openalex (`doi:10.17159/sajs.2022/11933#implied-volatility-timing-on-gold-and-oil`); text used: open-access PDF (https://sajs.co.za/article/download/11933/18105), read in memory, references and proofs removed (6,601 characters)
- One of several strategies in this paper: Implied volatility timing on gold and oil: Apply the falling implied volatility rule to commodities: hold GLD when ^GVZ is below its previous month-end level and USO when ^OVX is below its previous month-end level, 50% each, with cash otherwise. Instruments are GLD, USO, ^GVZ and ^OVX (the last two signal only), rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The falling implied volatility rule can be tested on gold and oil with GLD, USO and the free CBOE ^GVZ and ^OVX indices. It trades a different asset class from the main equity entry, although the transfer to commodities is our extension and not a test in the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find month-ends by grouping the history's dates by calendar month. The previous value is the last non-NaN index value in the calendar month before the decision date's month, and the current value is the last non-NaN value in the decision month up to the decision date. If either is missing for an index, set that slice to 0. Treat each slice separately, so a missing ^OVX value does not affect GLD. Always return 0 for ^GVZ and ^OVX.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ivtiming-goldoil-vanappel-2022 --match yes` (or `--match no --note "..."`)
