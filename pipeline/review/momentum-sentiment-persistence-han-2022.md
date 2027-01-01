# Winners-minus-Losers Momentum (3-Month Formation, 3-Month Holding) from the Sentiment Persistence Study (`momentum-sentiment-persistence-han-2022`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Persistence of investor sentiment and market mispricing (Xiao Han, Nikolaos D. Sakkas, Jo Danbolt, Arman Eshraghi, 2022). https://doi.org/10.1111/fire.12301
- Found by: openalex (`doi:10.1111/fire.12301`); text used: full text (https://openaccess.city.ac.uk/id/eprint/28213/1/The%20Financial%20Review%20-%202022%20-%20Han%20-%20Persistence%20of%20investor%20sentiment%20and%20market%20mispricing.pdf), read in memory, references and proofs removed (8,463 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The only portfolio rule the authors build and fully define themselves is a Jegadeesh-Titman winners-minus-losers momentum strategy on US stocks, which prices alone can reproduce on S&P 500 members. The earlier entry was wrong: the paper has no VIX gauge and no small-minus-large trade, and its sentiment results are regressions with no trading rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3); our own choice: S&P 500 members in place of NYSE/AMEX stocks; execution at the next session's close.
- Rule 2: found in the paper (Section 4.3); our own choice: The 3-month formation period is the first of the paper's tested values.
- Rule 3: found in the paper (Section 4.3); our own choice: Rounding of the decile size with floor(N/10).
- Rule 4: found in the paper (Section 4.3); our own choice: The 3-month holding period is the first of the tested values; monthly reset to equal weights.
- Rule 5: found in the paper (Section 4.3); our own choice: Sizing each side at 100% of NAV to express the return spread.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules use J=3, K=3 because the paper supposedly names no main combination. Section 4.3 singles out J=9, K=3 as the most successful (1.44% monthly alpha, t=3.97). Use a 9-month formation (close m-10 to m-1), one skipped month, and 3-month overlapping holding. (the paper: "The most successful strategy selects stocks over 9 months and holds them for 3 months")

## Notes from extraction to coding
Month-end closes are the last session's adjusted close of each calendar month in the history window; the decision date is month-end m. For each lag k in {0,1,2}: signal = P(m-1-k) / P(m-4-k) - 1 over the current columns that have both prices and a valid close on the decision date. Take n = floor(N/10) top and bottom names, breaking ties deterministically (for example by ticker). Each top name gets +1/(3n) and each bottom name -1/(3n); sum across k, so a stock can net to a smaller weight. Gross exposure must not exceed 2, so guard against floating-point excess. If a lag cannot be computed for lack of history, leave that third in cash. No SPY hedge or other ticker is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-sentiment-persistence-han-2022 --match yes` (or `--match no --note "..."`)
