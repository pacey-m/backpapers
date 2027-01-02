# G10 Delta Carry: Buy the Daily Rate Risers, Sell the Fallers (`delta-carry-gunes-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding Carry Trade Risks Using Bayesian Methods: A Comparison with Other Portfolio Risks from Currency, Commodity and Stock Markets (Gunes, Damla, 2012). https://doi.org/10.7916/d87m0fzb
- Found by: openalex (`doi:10.7916/d87m0fzb#delta-carry-change-in-short-rates`); text used: full text (https://academiccommons.columbia.edu/doi/10.7916/D8JH3T7C/download), read in memory, references and proofs removed (30,916 characters)
- One of several strategies in this paper: Delta carry (change in short rates): Rank the G10 currencies each day on the one-day change in their short-term interest rate, buy the top three and sell the bottom three with equal weights, rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a separate daily long-short currency portfolio ranked on the one-day change in short rates, and reports its return. This signal differs from the rate-level carry entry and can be computed from our daily rate differences, though our rate series are not the paper's daily 3-month LIBOR.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.53, annual return: None, annual vol: None
- Where: Table 1.1 (descriptive statistics of daily returns, 1987 to May 2010), row 'Delta Carry', Sharp column. Gross of trading costs, with the paper's 3-month LIBOR signal.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.4.1, Data and Summary Statistics); our own choice: Excluding the dollar from the ranking is our reading of the return formula.
- Rule 2: found in the paper (Section 1.4.1, definition of Delta Short Rate Carry); our own choice: The engine's rate series replace 3-month LIBOR.
- Rule 3: found in the paper (Section 1.4.1, Carry portfolio construction (Delta Carry uses the same calculations)); our own choice: The weight of one third per position.
- Rule 4: our own choice: The whole tie-handling rule.
- Rule 5: found in the paper (Section 1.4.1, Carry portfolio construction); our own choice: Execution at the next session's close is set by the engine.

## Notes from extraction to coding
The engine's rate difference is per pair. Convert it to 'currency minus USD': keep the sign for XXX_USD pairs and flip it for USD_XXX pairs (check the engine's base-minus-quote convention). Flip the position sign the same way for USD_XXX pairs. Round the one-day changes (for example to 8 decimals) before testing for ties, so floating-point noise from subtracting the US rate does not break them. Tie rule: build the slot vector [+1/3,+1/3,+1/3,0,0,0,-1/3,-1/3,-1/3] over signals sorted in descending order, then give each tie group the mean of its slots. On tied-out days return explicit zero weights, not 'no change', so earlier positions are closed. With no previous session, return zeros. If a currency's rate difference is missing on either day, leave it out; if fewer than six currencies remain, return zeros (our choice). With other than nine currencies, the middle zero slots shrink or grow. Do not replace the one-day change with a longer window, even if most days turn out to be flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review delta-carry-gunes-2012 --match yes` (or `--match no --note "..."`)
