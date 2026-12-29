# September Seasonality in the Euro, Swiss Franc and Swedish Krona (`fx-december-january-li-2011`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Monthly seasonality in currency returns: 1972-2010 (Bin Li, Benjamín Liu, Robert J. Bianchi, Jen‐Je Su, 2011). http://hdl.handle.net/10072/42725
- Found by: openalex (`title:monthly seasonality in currency returns 1972 2010#september-currency-seasonality`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/f039add3-114b-5cfa-a668-e7753eea6792/content), read in memory, references and proofs removed (1,533 characters)
- One of several strategies in this paper: September Currency Seasonality: Hold the euro, Swiss franc and Swedish krona (the currencies whose September return is significantly above other months) long against the US dollar in equal weight during September only, and stay flat otherwise. Trades EUR_USD, USD_CHF and USD_SEK with month-end entry and exit.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports a September effect: the euro, Swiss franc and Swedish krona earn significantly more against the dollar in September than in other months. This is a calendar rule that daily currency prices can test, although the authors' explicit trading suggestion concerns December and January.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Analysis and results, discussion of Table 3, p. 9)
- Rule 2: found in the paper (Data section, p. 7); our own choice: Equal weights of one third and gross exposure of 1; trading the finding as a long position.
- Rule 3: found in the paper (Data section, equation (1), p. 7); our own choice: The order timing needed to hold exactly over the calendar month.
- Rule 4: our own choice: Staying flat outside September.

## Notes from extraction to coding
Forex sessions are all weekdays. From the decision date d, compute the second weekday strictly after d (for example with pandas BDay(2), without holiday adjustments); invested if its month is 9. When the target is invested and the positions are already open, return 'no change' so the weights drift over the month as in the paper's monthly return. When the target is flat and there are no positions, return zero weights or no change. Note the signs: USD_CHF and USD_SEK are shorted to be long the franc and krona.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-december-january-li-2011 --match yes` (or `--match no --note "..."`)
