# G10 Currency Momentum on 3-Month Excess Returns (`g10-fx-3m-momentum-gyntelberg-2011`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress#g10-fx-3-month-momentum`); text used: full text (https://www.bis.org/publications/fx-strategies-periods-distress_1.pdf), read in memory, references and proofs removed (4,679 characters)
- One of several strategies in this paper: G10 FX 3-month momentum: Monthly, rank the nine G10 currencies against USD by trailing 3-month return. Go long the top 3 and short the bottom 3 with equal weights, using G10 currency pairs.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a 3-month currency momentum strategy (Momentum 3) that daily currency prices and interest differentials can test. The library list already shows a 3-month momentum entry built on the same idea; this is taken to be the abstract-only entry being redone from the full text, and should replace it rather than sit beside it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.043, annual vol: 0.099
- Where: Table 1, p. 34, row 'Momentum - 3 months': 25 currencies against USD, January 1985 to September 2011, net of bid-ask costs. The Sharpe ratio is shown only as a bar chart (Graph 2), with no number given.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Risk-return profiles for different strategies, p. 32); our own choice: Restricting the universe to the nine G10 currencies
- Rule 2: found in the paper (Momentum strategies, p. 31)
- Rule 3: found in the paper (Risk-return profiles, definition of excess return, p. 33); our own choice: Approximating the 3-month accrued differential with the one observed on the decision date
- Rule 4: found in the paper (Portfolio construction, p. 33); our own choice: Rounding 25% of nine currencies to 2 per side
- Rule 5: found in the paper (Portfolio construction, p. 33)

## Notes from extraction to coding
Use the last available close of each calendar month; the signal compares the current month-end with the month-end three months earlier, so it needs four month-end observations. Return no positions until they exist. The engine's interest difference for a pair is taken as base minus quote; flip its sign for USD_XXX pairs to get foreign minus US. Break ties by the order of the instruments list. If a currency lacks a price or rate, exclude it and keep 2 per side as long as at least 4 currencies are available, otherwise hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-fx-3m-momentum-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
