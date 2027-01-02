# Fibonacci Retracement Trading in Energy Crypto Tokens (`fib-energy-crypto-gurrib-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis, Energy Cryptos and Energy Equity Markets (Ikhlaas Gurrib, 2022). https://doi.org/10.32479/ijeep.11015
- Found by: openalex (`doi:10.32479/ijeep.11015#fibonacci-retracement-trading-in-energy-cryptocurrencies`); text used: full text (https://econjournals.com/index.php/ijeep/article/download/11015/6680), read in memory, references and proofs removed (9,618 characters)
- One of several strategies in this paper: Fibonacci retracement trading in energy cryptocurrencies: The same daily retracement rule (50-day slope trend, levels from the previous trend's high and low, long and short on 23.6% and 61.8% crossings) applied to the energy tokens SNC, POWR, GRID and TSL.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors apply their Fibonacci retracement rule to four energy tokens, and the signal needs only daily closes. Yahoo Finance has no prices for GRID and TSL, so only SNC and POWR are traded, which together with several unstated details makes it a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Figure 3 caption, p. 257); our own choice: The Yahoo symbols, leaving out GRID and TSL for lack of data, and next-close execution.
- Rule 2: found in the paper (Section 4.3, p. 253); our own choice: Daily rolling re-estimation and treating a zero slope as a downtrend.
- Rule 3: found in the paper (Section 5.3, p. 254); our own choice: Defining the period as the last completed run of one slope sign, and the start-up fallback.
- Rule 4: found in the paper (Section 4.1, p. 253, with Section 5.3, where breaks during uptrends are called support violations)
- Rule 5: found in the paper (Section 5.3, position table, p. 262); our own choice: Comparing both closes with the level in force on the signal day.
- Rule 6: found in the paper (Table 3 note, p. 265); our own choice: Counting from 2018-01-01 and no closing at the end of a window.
- Rule 7: our own choice: Unit size of 5% of NAV, the gross cap and trading only on signal days.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Levels are reversed. Rules use H−rD in uptrends and L+rD in downtrends. The paper makes equation (5), L+rD, the support levels, and analyses uptrend breaks as support violations; equation (6), H−rD, is resistance. Use L+rD in uptrends and H−rD in downtrends, and drop the claim that the paper is unclear. (the paper: "equation (5) applies for support levels, equation (6) is applicable for resistance levels")

## Notes from extraction to coding
GRID-USD and TSL-USD have no Yahoo data and are deliberately left out; the universe is SNC-USD and POWR-USD, and the 5% unit size stays the same.

Level formulas follow the paper: L + r*D in uptrends and H - r*D in downtrends. This is the reverse of the common charting convention, so do not swap them. In uptrends the 0.236 level lies below the 0.618 level; in downtrends it lies above it.

The function should rebuild trend labels, trend periods, levels and unit counts from the full price history at each call, so it is deterministic and stateless. Trend labels start on the first day with 50 valid closes (late December 2017 for coins starting 2017-11-09). Signals are counted only for days from 2018-01-01.

Handle each token on its own non-missing closes and never forward-fill to create signals. A token with no price on the decision date gets no new signal. If its data have ended for good, set its weight to 0, judging this only from data up to the decision date. Skip zero or negative prices.

If D = 0, there are no signals that day. Use strict inequalities for crossings. As long as D > 0, a buy and a sell cannot both occur for one token on one day, because a single close-to-close move has one direction.

Return 'no change' when no token has a signal on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fib-energy-crypto-gurrib-2022 --match yes` (or `--match no --note "..."`)
