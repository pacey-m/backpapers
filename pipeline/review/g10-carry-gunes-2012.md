# Daily G10 Carry Trade: Three High-Rate against Three Low-Rate Currencies (`g10-carry-gunes-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding Carry Trade Risks Using Bayesian Methods: A Comparison with Other Portfolio Risks from Currency, Commodity and Stock Markets (Gunes, Damla, 2012). https://doi.org/10.7916/d87m0fzb
- Found by: openalex (`doi:10.7916/d87m0fzb`); text used: full text (https://academiccommons.columbia.edu/doi/10.7916/D8JH3T7C/download), read in memory, references and proofs removed (30,916 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The author defines a daily G10 carry portfolio (long the three highest-rate currencies, short the three lowest) and reports its Sharpe ratio, and it can be built directly from currency pairs and their interest rates. The headline Markov-switching allocation mixes currency carry with stock factor portfolios, which one engine universe cannot hold, so it is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.62, annual return: None, annual vol: None
- Where: Table 1.1 (Descriptive Statistics for Return Data), Carry row, Sharp column: daily returns of the daily-rebalanced G10 carry portfolio, January 1987 to May 2010, before trading costs. Table 4.15 gives 0.67 for the Carry input portfolio in the weekly-data allocation chapter.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.4.1, Data and Summary Statistics); our own choice: Excluding the US dollar from the ranking, inferred from the portfolio being dollar-neutral
- Rule 2: found in the paper (Section 1.4.1, Data and Summary Statistics); our own choice: Alphabetical tie-break
- Rule 3: found in the paper (Section 1.4.1, Data and Summary Statistics); our own choice: Weight of 1/3 of NAV per currency
- Rule 4: found in the paper (Section 1.4.1, Data and Summary Statistics)

## Notes from extraction to coding
Build a per-currency rate difference versus USD from the engine's pair rate difference: for XXX_USD pairs use it as given; for USD_XXX pairs flip the sign. Check the engine's sign convention (rate of the currency held long minus rate of the currency paid). Sort deterministically by (rate difference, currency code). If a currency has no rate or price on a date, leave it out of the ranking; if fewer than 6 currencies are available, hold no position. Return the full target weights every session rather than 'no change', because the paper rebalances daily. No warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-carry-gunes-2012 --match yes` (or `--match no --note "..."`)
