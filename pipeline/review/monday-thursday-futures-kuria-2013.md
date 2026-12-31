# Buy Monday, Sell Thursday across Non-Equity Futures (`monday-thursday-futures-kuria-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Stock Market Anomalies: A Study of Seasonal Effects on Average Returns of Nairobi Securities Exchange (Allan Muchemi Kuria, George Kamau Riro, 2013). https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf
- Found by: openalex (`title:stock market anomalies a study of seasonal effects on average returns of nairobi securities exchange#monday-to-thursday-trade-across-futures`); text used: full text (https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf), read in memory, references and proofs removed (5,939 characters)
- One of several strategies in this paper: Monday-to-Thursday trade across futures: Apply the same buy-at-Monday-close, sell-at-Thursday-close rule, decided daily, to an equal-weighted set of non-equity futures: ZN=F, GC=F, CL=F, HG=F, ZC=F, 6E=F and 6J=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's discussion section proposes buying on Monday and selling on Thursday to exploit its day-of-the-week findings. That rule needs only daily closes, so the authors' rule can be applied unchanged to a set of non-equity futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The seven futures markets, the equal weights and the gross exposure of 1.0.
- Rule 2: found in the paper (Section 5.0, p. 214); our own choice: Trading at the closing price.
- Rule 3: found in the paper (Section 5.0, p. 214); our own choice: The decision-day mapping and holiday handling needed for next-close execution.
- Rule 4: found in the paper (Section 5.0, p. 214); our own choice: The decision-day mapping and leaving the uninvested capital idle.

## Notes from extraction to coding
Take the weekday from the last date in the price window (Monday=0): {0, 1, 4} are entry or hold days and {2, 3} are exit or flat days. 'Position held' means any non-zero current position. Do not rebalance back to 1/7 while holding; return no change. On the first decision, if it falls on a Wednesday or Thursday, stay flat. If a market has no valid price at entry, give it weight 0 and leave the others at 1/7.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monday-thursday-futures-kuria-2013 --match yes` (or `--match no --note "..."`)
