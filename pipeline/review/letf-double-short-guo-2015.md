# Double Short of Leveraged Energy ETFs (DIG and DUG) (`letf-double-short-guo-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding the Tracking Errors of Commodity Leveraged ETFs (Kevin Guo, Tim Leung, 2016). https://arxiv.org/abs/1610.09404
- Found by: arxiv (`arxiv:1610.09404`); text used: full text (https://arxiv.org/pdf/1610.09404), read in memory, references and proofs removed (1,893 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 4 states and backtests a trade: short both a +2x and a -2x leveraged ETF on the same reference in equal amounts and hold for a fixed period. The funds are US-listed ETFs with daily prices, so it can be built as the authors define it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Figure 9 caption)
- Rule 2: found in the paper (Section 4, backtest description)
- Rule 3: found in the paper (Section 4, Figure 9 caption); our own choice: Back-to-back weekly holding periods instead of overlapping windows starting every day.
- Rule 4: found in the paper (Section 1, outline of the paper)

## Notes from extraction to coding
On every weekly call return DIG = -0.5 and DUG = -0.5, including the first call, so that the drifted weights are reset each week. Never return 'no change' on a rebalance date. If either ticker has no price on the decision date, hold no position in both.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review letf-double-short-guo-2015 --match yes` (or `--match no --note "..."`)
