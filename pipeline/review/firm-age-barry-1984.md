# Firm Age: Recently Listed versus Seasoned Stocks (`firm-age-barry-1984`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Differential information and the small firm effect (Christopher B. Barry, Stephen J. Brown, 1984). https://doi.org/10.1016/0304-405x(84)90026-6
- Found by: openalex (`doi:10.1016/0304-405x(84)90026-6`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper links returns to how long a firm's information history is, and recent listing can be detected from where a stock's daily price series begins. This gives a testable, though loose, long-young, short-seasoned spread within the S&P 500.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the data start as the first row of the price frame where the count of non-NaN columns is >= 300; if no row qualifies, return no positions. 'Position of first closing price' is the row index of first_valid_index relative to the data start; young means index > 20. A first price before the data start counts as seasoned. Later gaps in a series do not affect age. The age comes from the full price history of the column within the window, not from the date the stock joined the index. If the engine only supplies prices from the date of index membership, the signal would be wrong, so check this. The long weight per name is min(0.5/n_young, 0.05), and the short total is n_young times that weight, spread equally over the seasoned names. Do not carry over positions in stocks that have left the index.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review firm-age-barry-1984 --match yes` (or `--match no --note "..."`)
