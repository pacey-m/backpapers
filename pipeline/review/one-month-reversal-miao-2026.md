# One-Month Reversal with a Holding Buffer in S&P 500 Stocks (`one-month-reversal-miao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Accessibility-Driven Consensus in Trading Signals: A Strict Intersection Approach from Global Financial Apps (Xiang Miao, 2026). https://doi.org/10.32629/memf.v7i6.5722
- Found by: openalex (`doi:10.32629/memf.v7i6.5722#one-month-reversal-in-s-p-500-stocks`); text used: full text (https://en.front-sci.com/index.php/memf/article/view/5722/5993), read in memory, references and proofs removed (3,054 characters)
- One of several strategies in this paper: One-month reversal in S&P 500 stocks: Buy S&P 500 members whose past one-month return ranks in the bottom 10% and hold each until it leaves the bottom 30%, long only as in the paper's Table 2.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Table 2 of the paper gives a '1-Month Reversal' model with an explicit rule: enter in the bottom 10% of one-month returns and exit on leaving the bottom 30%. It can be tested on S&P 500 members with daily closes, with the universe, frequency and weighting filled in by us.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 498); our own choice: S&P 500 point-in-time members as the universe
- Rule 2: found in the paper (Table 2, row '1-Month Reversal'); our own choice: Month-end to month-end measurement and monthly ranking
- Rule 3: found in the paper (Table 2, row '1-Month Reversal')
- Rule 4: found in the paper (Table 2, row '1-Month Reversal'); our own choice: Month-end checks; selling stocks that leave the index or lack data
- Rule 5: our own choice: Long-only equal weighting at 100% of NAV, reset monthly

## Notes from extraction to coding
Month-end closes are the last session of each calendar month in the history passed in. Rank fraction = ascending rank / N, using rank(method='first') over columns sorted by ticker so that ties are deterministic. Current holdings are the stocks with nonzero positions; on the first decision there are none, so only the bottom 10% are bought. Return target weights of 1/n for the held set and 0 for everything else. Do not forward-fill missing prices to create a return.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review one-month-reversal-miao-2026 --match yes` (or `--match no --note "..."`)
