# G10 Short-Term Currency Momentum (`carry-momentum-combo-g10-nucera-2021`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2024). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049#g10-short-term-currency-momentum`); text used: full text (https://www.repository.cam.ac.uk/bitstreams/9a6c78e9-f99e-47c8-842a-9d2568e1857c/download), read in memory, references and proofs removed (8,624 characters)
- One of several strategies in this paper: G10 short-term currency momentum: Each month-end, sort the nine G10 currencies against the dollar into five portfolios on their past 1-month excess return; hold the top portfolio long and the bottom one short, equal-weighted, for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds a short-term (1-month) currency momentum strategy, a quintile sort with a high-minus-low spread, as one of its test-asset strategies. It can be tested directly on G10 currency pairs with daily rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.069, annual vol: None
- Where: Section 3.1, p. 17: average annual excess return of the short-term momentum high-minus-low portfolio (49 currencies, November 1983 to December 2017). The main text gives no Sharpe ratio for this tradable spread; it is in Internet Appendix Table A3, which was not available.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, FX data); our own choice: Restricting the universe to the G10 currencies
- Rule 2: found in the paper (Section 2.1, FX excess returns, Equation (14)); our own choice: Ranking on excess rather than spot return, approximating the forward premium with the rate difference divided by 12, and the fallback when the previous rate difference is unavailable
- Rule 3: found in the paper (Section 2.2, Test assets); our own choice: Two currencies in each of the top and bottom portfolios
- Rule 4: found in the paper (Section 3.1, Currency portfolios)
- Rule 5: found in the paper (Introduction, p. 4)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The signal adds the rate difference read at month-end t to the spot return from t-1 to t. Equation (14) uses the forward set at the start of the return month, so d should be the rate difference at the previous month-end (t-1), divided by 12. (the paper: "the excess return results from buying the foreign currency in the forward market")

## Notes from extraction to coding
Work in foreign-currency space (invert USD_XXX prices and negate their rate difference), rank, then flip the sign of the weight for USD_XXX pairs. S(t-1) is the last available price of the previous calendar month. d(t-1) is the rate difference as of that same date, not the decision date's. If the data interface gives past rate differences, read it for that date. If it only gives the decision date's value, keep the value read on each call, tagged with its date, and use it at the next month-end only if it belongs to the previous calendar month; otherwise fall back to the current value. Return no positions if the previous month-end price is missing or fewer than 5 currencies have a valid signal. Break ties deterministically by the order of the instruments list.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: forbidden_calls: line 109: attribute '.__getitem__' is not allowed (no dunder attributes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-combo-g10-nucera-2021 --match yes` (or `--match no --note "..."`)
