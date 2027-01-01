# December-January Seasonality in Currencies against the US Dollar (`fx-december-january-li-2011`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Monthly seasonality in currency returns: 1972-2010 (Bin Li, Benjamín Liu, Robert J. Bianchi, Jen‐Je Su, 2011). http://hdl.handle.net/10072/42725
- Found by: openalex (`title:monthly seasonality in currency returns 1972 2010`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/f039add3-114b-5cfa-a668-e7753eea6792/content), read in memory, references and proofs removed (1,533 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state a calendar trade (long foreign currencies against the dollar in December, short them in January) and report the December and January returns of each currency. All the headline currencies are in our forex data, so the rule can be tested in full. September is only a secondary pattern that the authors do not turn into a trade.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Analysis and results, discussion of Table 3); our own choice: Equal 20% weights and 100% gross exposure; applying the trade to these five rather than to all currencies studied.
- Rule 2: found in the paper (Data section, Equation (1)); our own choice: Last weekday as the month end, and deciding one session early so the fill is at the month-end close.
- Rule 3: found in the paper (Analysis and results, discussion of Table 4); our own choice: Equal 20% weight per currency.
- Rule 4: found in the paper (Analysis and results, discussion of Table 4); our own choice: Equal 20% weight per currency.
- Rule 5: found in the paper (Analysis and results, discussion of Table 2); our own choice: Holding no position from February to November; the paper states a trade only for December and January.

## Notes from extraction to coding
For decision date t, compute the second weekday after t with pandas business-day arithmetic (Monday to Friday, no holiday calendar). Its month gives the target state: 12 = long, 1 = short, otherwise flat. This uses only the calendar, not future prices. Return 'no change' when the current positions already have the target's signs (or are empty when the target is flat). On the first call, if the target is long or short and nothing is held, open the position. Do not rebalance within a month. USD_CHF and USD_SEK are quoted as dollars per the foreign currency's inverse (USD is the base), so being long the foreign currency means a negative weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-december-january-li-2011 --match yes` (or `--match no --note "..."`)
