# Implied Skewness Market Timing with the CBOE SKEW Index (`implied-skew-timing-vanappel-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Determining safe retirement withdrawal rates using forward-looking distributions (Vaughan Van Appel, Eben Maré, 2022). https://doi.org/10.17159/sajs.2022/11933
- Found by: openalex (`doi:10.17159/sajs.2022/11933#implied-skewness-timing-with-the-cboe-skew-index`); text used: open-access PDF (https://sajs.co.za/article/download/11933/18105), read in memory, references and proofs removed (6,601 characters)
- One of several strategies in this paper: Implied skewness timing with the CBOE SKEW index: At each month-end, hold SPY for the next month if risk-neutral skewness has risen, meaning ^SKEW (signal only) closed lower than at the previous month-end; otherwise hold cash. Monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's risk-neutral skewness signal can be proxied for the US market by the free CBOE SKEW index, traded in SPY. It uses a different signal from a volatility-based timing rule and is out of the market often enough to differ from buy-and-hold.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the month-end series from the price history by dropping NaNs in ^SKEW and taking the last value in each calendar month. Require that the last two entries belong to the current month of the decision date and the calendar month immediately before it; otherwise return SPY weight 0. Do not forward-fill a value across months. The first decision only needs one prior month of history. ^SKEW must appear in the universe with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review implied-skew-timing-vanappel-2022 --match yes` (or `--match no --note "..."`)
