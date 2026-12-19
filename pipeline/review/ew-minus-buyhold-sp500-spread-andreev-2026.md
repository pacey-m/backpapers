# S&P 500 Equal-Weight Rebalanced Minus Buy-and-Hold Spread (`ew-minus-buyhold-sp500-spread-andreev-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Non-Extractability of the Rebalancing Premium (Maksim Aleksandrovich Andreev, Joseph Howden, 2026). https://doi.org/10.2139/ssrn.7718659
- Found by: ssrn (`doi:10.2139/ssrn.7718659#equity-large-cap-rebalancing-premium-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Equity large-cap rebalancing premium spread: Long an equal-weight, monthly-rebalanced basket of large US stocks and short a buy-and-hold basket with the same starting weights (the paper uses 122 large caps, 2007-2026). It could be tested on the S&P 500 members' largest names with the same yearly-reset construction.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The equity spread (equal-weight monthly-rebalanced basket minus a buy-and-hold basket with identical yearly starting weights) can be built from daily adjusted closes of point-in-time S&P 500 members. Only the abstract is available, so details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: -0.00685, annual vol: None
- Where: Abstract: realized rebalancing premium vs buy-and-hold of identical starting weights is -68.5 bps/yr in equity (NW t -0.61) over 122 US large caps, 2007-2026; no Sharpe given.

## Notes from extraction to coding
On each month-end, locate the latest December month-end row in the price window (or the first month-end row of the window if none exists). Compute ratios P_t/P_reset only for columns with non-NaN prices on both dates. Net weight = 1/N minus the drifted weight (zero for names missing from a leg). Keep sum of |w| <= 2. The 700-session window covers at most about 2.7 years, so the reset date is always within the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ew-minus-buyhold-sp500-spread-andreev-2026 --match yes` (or `--match no --note "..."`)
