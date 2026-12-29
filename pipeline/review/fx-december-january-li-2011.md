# December-January Seasonality in Major Currencies (`fx-december-january-li-2011`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Monthly seasonality in currency returns: 1972-2010 (Bin Li, Benjamín Liu, Robert J. Bianchi, Jen‐Je Su, 2011). http://hdl.handle.net/10072/42725
- Found by: openalex (`title:monthly seasonality in currency returns 1972 2010`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/f039add3-114b-5cfa-a668-e7753eea6792/content), read in memory, references and proofs removed (1,533 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper proposes a clear calendar trade: long foreign currencies against the US dollar in December and short them in January. It can be tested directly on daily G10 spot rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Analysis and results, Table 3 discussion, p. 9)
- Rule 2: our own choice: Equal 20% notional per currency, 100% gross.
- Rule 3: found in the paper (Analysis and results, p. 10)
- Rule 4: found in the paper (Analysis and results, p. 10)
- Rule 5: found in the paper (Analysis and results, p. 9); our own choice: Holding no position from February to November.
- Rule 6: found in the paper (Data section, p. 7); our own choice: Daily decision timing so that trades fill at month-end closes.

## Notes from extraction to coding
Sessions are weekdays. Compute t+1 and t+2 with pandas BDay (or by skipping weekends) from the decision date; do not use future price data. The target state is determined by the month of t+2: 12 = long foreign, 1 = short foreign, else flat. The previous session's state is determined the same way from the month of t+1 (the second weekday after t-1). Return weights only when the two states differ, otherwise 'no change'. On the very first call, if the state is December or January and no position is held, set the weights. USD_CHF and USD_SEK have inverted signs because the foreign currency is the quote currency.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-december-january-li-2011 --match yes` (or `--match no --note "..."`)
