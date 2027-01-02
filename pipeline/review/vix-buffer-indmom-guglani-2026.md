# Industry Momentum with a VIX-Dependent Switching Buffer (`vix-buffer-indmom-guglani-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: When Should an Equity Signal Pay to Trade? (Devanshi Guglani, 2026). https://doi.org/10.5281/zenodo.25851601
- Found by: openalex (`doi:10.5281/zenodo.25851601`); text used: full text (https://zenodo.org/records/25851602/files/Quantpedia-Momentum.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a full monthly rule: 12-1 industry momentum, top three, with a VIX-dependent switching buffer. Point-in-time industry returns cannot be rebuilt from index members (only decision-date members are visible), so industry ETFs stand in for nine of the ten industries, as a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.78, annual return: 0.1999, annual vol: 0.234
- Where: Adaptive policy, January 2019 to December 2025, net of 5 bp per dollar traded, on the French ten industry portfolios. Sharpe and net CAGR from Exhibit 1 (p. 1); net volatility from Exhibit 2 (p. 2).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Page 2, step 1 'Freeze the ranking'); our own choice: ETF stand-ins for the industry portfolios and leaving out consumer durables
- Rule 2: found in the paper (Page 2, step 1 'Freeze the ranking')
- Rule 3: found in the paper (Page 2, step 1 'Freeze the ranking')
- Rule 4: found in the paper (Page 2, step 2 'Determine how far a challenger must lead'); our own choice: A missing VIX reading counts as no stress
- Rule 5: found in the paper (Page 2, step 2 'Determine how far a challenger must lead')
- Rule 6: found in the paper (Page 2, step 3 'Trade after the decision')
- Rule 7: found in the paper (Page 2, step 3 'Trade after the decision')

## What a second reading of the paper found
Sent back for correction before the code was written.

- The score applies decision-date membership and share counts to the whole past year, so later index entrants, often recent winners, inflate past industry returns. The paper compounds value-weighted daily portfolio returns. Compound daily industry returns using each past date's members (or prior month-end's) and market values, starting later if needed. (the paper: "Use the value-weighted daily returns of the ten US industry portfolios")

## Notes from extraction to coding
Month-end levels are the adjusted closes on the last NYSE session of each calendar month; for a decision in month m use the month-ends of m-1 and m-12.

The incumbents are the ETFs currently held (nonzero weight). If there are no positions, take the top three. Always return the three target weights of 1/3, not 'no change', so that weights are reset every month.

For the VIX percentile, use the non-missing ^VIX observations strictly before the reading's date and take the last 252, with numpy's default linear percentile. If fewer than 252 exist, treat the month as not stressed.

Return no positions until all nine ETFs have the month-end prices needed for the score.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: forbidden_calls: line 81: attribute '.__getitem__' is not allowed (no dunder attributes); line 84: attribute '.__getitem__' is not allowed (no dunder attributes); line 85: attribute '.__getitem__' is not allowed (no dunder attributes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-buffer-indmom-guglani-2026 --match yes` (or `--match no --note "..."`)
