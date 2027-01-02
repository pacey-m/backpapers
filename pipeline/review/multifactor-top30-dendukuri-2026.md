# Five-Signal Multifactor Stock Ranking (Top 30 of 50) (`multifactor-top30-dendukuri-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: An Empirical Study of Volatility Regimes in a Multifactor Equity Portfolio (Rithwik Dendukuri, 2026). https://doi.org/10.67521/sjbe.2026.018
- Found by: openalex (`doi:10.67521/sjbe.2026.018`); text used: full text (https://doi.org/10.67521/sjbe.2026.018), read in memory, references and proofs removed (1,449 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly ranking of 50 named large caps, and its signals can be computed from daily prices and SEC filings, so the authors' own list is ranked. The list was chosen in hindsight, so results before 2027 carry selection bias, which is recorded in the deviations.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.26, annual return: 0.223, annual vol: 0.171
- Where: Table 1 (Section 4.1), full-sample net-of-cost portfolio on the paper's fixed 50-stock universe with a static fundamental snapshot; also the ALL row of Table 2 (2,452 days).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Data and Universe; ticker list in the Appendix); our own choice: The S&P 500 membership test and the 253-close test over the lookback only.
- Rule 2: found in the paper (Section 2.3, Factor Construction)
- Rule 3: found in the paper (Section 2.3, Factor Construction); our own choice: Exact accounting definitions, fallbacks and treatment of negative earnings or equity; point-in-time filings in place of a static Yahoo snapshot.
- Rule 4: found in the paper (Appendix, Data Handling and Considerations)
- Rule 5: found in the paper (Appendix, Data Handling and Considerations)
- Rule 6: found in the paper (Section 1, Introduction); our own choice: Resolved the conflict with the four-term formula in favour of five signals, as in the paper's code.
- Rule 7: found in the paper (Section 2.5, Portfolio Selection)
- Rule 8: found in the paper (Section 2.5, Portfolio Selection)
- Rule 9: found in the paper (Section 2.5, Portfolio Selection)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules rank all S&P 500 members, so 30 holdings become the top 6% instead of 60%. The paper ranks 50 named tickers (Appendix), which are usable from the available data; no data or engine limit forces the change. Rank those 50 (each while a member) and hold the top 30, noting the hindsight bias. (the paper: "evaluated over a fixed universe of 50 large-cap U.S. equities")

## Notes from extraction to coding
Use SP500_ACCOUNTS and keep only the columns in the 50-ticker list; compute medians, percentiles and z-scores on those eligible names only, never on the whole index. Match tickers to the engine's naming (for example BRK-B may appear as BRK.B, and META may appear under FB in older data); treat them as the same stock. Do not add other index members as substitutes for a missing name. Compute returns without forward filling (pct_change(fill_method=None)); eligibility needs 253 non-missing closes in the trailing window. Latest equity and debt come from the most recent period end available, quarterly or annual. The four quarters summed for net income must be consecutive and all present, otherwise use the fiscal-year fallback. Match the year-earlier quarter by period end about one year before (not blindly by position if there are gaps). Revenue growth is missing if the year-earlier revenue is zero or negative. A stock with all four company values missing stays eligible and receives the medians. Banks may lack the debt items and then receive the median. Apply the median fill first, then clipping (pandas linear quantiles), then z-scores (ddof=1). If a signal has no available value at all, its z-score is 0 for everyone. Sort by (score, momentum z) descending with a deterministic last key (ticker). If fewer than 30 listed stocks are eligible, hold no position (should not happen after the warm-up). Do not use VIX or SPY in the strategy.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review multifactor-top30-dendukuri-2026 --match yes` (or `--match no --note "..."`)
