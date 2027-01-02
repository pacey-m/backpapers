# 12/26-Day EMA Crossover on a Euro Exchange Rate (`ema-crossover-fx-moanta-2018`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: CHARACTERISTICS OF FOREX MARKET AND TRADING STRATEGIES BASED ON TECHNICAL ANALYSIS (Ph. D Student Moanţă Cristian-Paul, Ph. D Student Ioana Genoveva-Mihaela, 2018). http://feaa.ucv.ro/RTE/030-3.pdf
- Found by: openalex (`title:characteristics of forex market and trading strategies based on technical analysis`); text used: full text (https://feaa.ucv.ro/RTE/030-3.pdf), read in memory, references and proofs removed (3,229 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and back-tests a 12/26-day EMA crossover on a currency pair, which daily rates can reproduce. EUR/RON is not available, so it is built on a G10 euro pair and graded as a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 27); our own choice: EUR_USD replaces the paper's EUR/RON
- Rule 2: found in the paper (Section 3, p. 40); our own choice: smoothing factor 2/(n+1) and recursive initialisation
- Rule 3: found in the paper (Section 3, p. 39); our own choice: 100% position size and keeping the position when the averages are equal
- Rule 4: found in the paper (Section 3, p. 40); our own choice: daily decisions and no extra filters or stops

## Notes from extraction to coding
Use pandas ewm(span=12, adjust=False).mean() and ewm(span=26, adjust=False).mean() on the full EUR_USD history passed in. Require at least 26 observations before taking a position, which the history from 1999 easily satisfies. The position follows the sign of EMA12 minus EMA26 (a state, not only the crossing day), so the first decision takes a position at once. If the difference is exactly zero, return no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ema-crossover-fx-moanta-2018 --match yes` (or `--match no --note "..."`)
