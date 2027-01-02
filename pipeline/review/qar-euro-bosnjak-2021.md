# Quantile Autoregression Signals on Euro Crosses (`qar-euro-bosnjak-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Market Efficiency of Euro Exchange Rates and Trading Strategies (Mile Bošnjak, Ivan Novák, Davor Vlajčić, 2021). https://doi.org/10.2478/ngoe-2021-0008
- Found by: openalex (`doi:10.2478/ngoe-2021-0008`); text used: full text (https://www.sciendo.com/pdf/10.2478/ngoe-2021-0008), read in memory, references and proofs removed (7,291 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper estimates next-day dependence in daily euro exchange rates and only suggests trading ideas, without forming or testing a portfolio. Its reported pattern can be traded with our daily currency data on four of the nine pairs it finds predictable, using a trading rule that is ours.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 10); our own choice: Restricting to the four of the nine predictable pairs that are in the G10 data.
- Rule 2: found in the paper (Research Data and Empirical Results, p. 13); our own choice: Ranking the last raw return in an expanding window, the 250-return minimum and the nearest-quantile mapping.
- Rule 3: found in the paper (Findings on Table 1, p. 13); our own choice: Turning the finding into a short position; quantile boundaries follow rule 2.
- Rule 4: found in the paper (Discussion of Table 2, p. 13); our own choice: Turning the finding into a long position; quantile boundaries follow rule 2.
- Rule 5: found in the paper (Discussion of Table 3, p. 14); our own choice: Turning the finding into a long position; staying flat after a fall near the median.
- Rule 6: found in the paper (Discussion of Table 3, p. 14); our own choice: Turning the finding into a long position; quantile boundaries follow rule 2.
- Rule 7: our own choice: Equal 25% weights per pair and zero weight when inactive.
- Rule 8: found in the paper (Discussion of Table 2, p. 14); our own choice: Daily recomputation of positions and execution at the next session's close.

## Notes from extraction to coding
For each pair, drop NaNs, take log differences of the whole price history passed in, and rank the last return within it (the last return included). k = int(min(9, max(1, math.floor(10*p + 0.5)))). Active sets: EUR_JPY short when (r<0 and k in {1,2}) or (r>0 and k in {6,7,8,9}); EUR_AUD long when r>0 and k in {7,8,9}; EUR_SEK long when r>0 and k in {5,8,9}; EUR_NOK long when (r<0 and k in {1,2,3}) or (r>0 and k in {7,8,9}). r == 0 means flat. Return the full set of four weights on every decision date (never 'no change'). If a pair has no new price on date t or fewer than 250 returns, give it weight 0. Do not re-estimate any regression.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review qar-euro-bosnjak-2021 --match yes` (or `--match no --note "..."`)
