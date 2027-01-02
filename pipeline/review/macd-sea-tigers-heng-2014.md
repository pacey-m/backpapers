# MACD Signal-Line Crossover on Southeast Asian 'Tiger Cub' Equity Markets (`macd-sea-tigers-heng-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Trading with Tigers: A Technical Analysis of Southeast Asian Stock Index Futures (Panha Heng, Scott James Niblock, 2014). https://doi.org/10.1080/10168737.2014.928895
- Found by: openalex (`doi:10.1080/10168737.2014.928895#macd-signal-line-crossover-on-southeast-asian-equity-markets`); text used: full text (https://researchportal.scu.edu.au/view/delivery/61SCU_INST/1267275350002368/1367453710002368), read in memory, references and proofs removed (5,342 characters)
- One of several strategies in this paper: MACD signal-line crossover on Southeast Asian equity markets: For the Indonesian, Malaysian, Philippine and Thai index futures, go long when the MACD (12-day minus 26-day EMA) crosses above its 9-day EMA and short when it crosses below, checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define the MACD rule in full and report it for all four markets, and its daily long/short signal is much faster than the 20/100-day crossover already in the library. It needs only closing prices, but the local index futures must be replaced by US-listed country ETFs, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data); our own choice: US-listed country ETFs instead of the futures, and combining the markets in equal 25% sleeves.
- Rule 2: found in the paper (Section 3.2, equation (4)); our own choice: Starting each average at the first available value and using all history.
- Rule 3: found in the paper (Section 3.2, MACD definition, equation (5))
- Rule 4: found in the paper (Section 3.2, below equation (5))
- Rule 5: found in the paper (Section 3.2, equations (6) and (7)); our own choice: Keeping the previous position when the lines are exactly equal.
- Rule 6: found in the paper (Section 3.2, last paragraph on transaction costs); our own choice: Taking the direction of the most recent cross at the start of the backtest.
- Rule 7: found in the paper (Section 3.2, assumptions and limitations); our own choice: Trading at the next close and resetting all sleeves only when a position no longer matches its signal.

## Notes from extraction to coding
For each ETF: fast = close.ewm(alpha=2/12, adjust=False).mean(); slow = close.ewm(alpha=2/26, adjust=False).mean(); macd = fast - slow; signal = macd.ewm(alpha=2/9, adjust=False).mean(). Do not use span=, which gives 2/(n+1). State = sign(macd - signal), with zeros replaced by NaN and forward-filled; a NaN state (first row) means weight 0. Compute on each ETF's own non-missing closes. Require about 100 sessions of history before taking a position; data from 2015 covers this well before 2018. Return 'no change' only if every held position's sign equals its current state; otherwise return the full target vector of +/-0.25, so the first decision enters all positions. Gross exposure is 1.0. Expect frequent reversals, roughly every two to three weeks per market.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-sea-tigers-heng-2014 --match yes` (or `--match no --note "..."`)
