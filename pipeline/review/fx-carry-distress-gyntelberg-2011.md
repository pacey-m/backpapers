# G10 FX Carry: Long High-Rate, Short Low-Rate Currencies (`fx-carry-distress-gyntelberg-2011`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress`); text used: full text (https://www.bis.org/publications/fx-strategies-periods-distress_1.pdf), read in memory, references and proofs removed (4,679 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's first and most prominent strategy is a monthly carry sort, long the top 25% and short the bottom 25% of currencies by interest differential against the dollar. It can be tested directly on G10 currency pairs with their interest rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.074, annual vol: 0.099
- Where: Table 1, p. 34: carry trade, 25 currencies against USD, January 1985 to September 2011, mean excess return and volatility per annum, adjusted for bid-ask costs. The Sharpe ratio is shown only as a bar chart (Graph 2), with no printed number.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Risk-return profiles for different strategies, p. 32); our own choice: restriction to the nine non-dollar G10 currencies
- Rule 2: found in the paper (Risk-return profiles for different strategies, p. 32)
- Rule 3: found in the paper (Portfolio construction, p. 33); our own choice: rounding 25% of 9 to 2 currencies
- Rule 4: found in the paper (Portfolio construction, p. 33); our own choice: rounding 25% of 9 to 2 currencies
- Rule 5: found in the paper (Portfolio construction, p. 33); our own choice: 100% of NAV notional on each side

## Notes from extraction to coding
Currency differential = pair rate difference (base minus quote) for XXX_USD pairs, and its negative for USD_XXX pairs. Pair weight: +0.5 for a long XXX_USD currency, -0.5 for a long USD_XXX currency, reversed for shorts. Rank with a stable sort and break ties by the order of the instruments list. If fewer than 9 currencies have a valid differential, rank the valid ones and keep n = max(1, round(0.25 * count)) per side. If fewer than 4 are valid, hold nothing. Trade from the first month-end; no price lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-distress-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
