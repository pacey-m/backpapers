# Long-Term Reversal in Commodity Futures (`commodity-ltr-richards-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Winner-Loser Reversals in National Stock Market Indices: Can They be Explained? (Anthony J. Richards, 1997). https://doi.org/10.1111/j.1540-6261.1997.tb02755.x
- Found by: openalex (`doi:10.2307/2329478#long-term-reversal-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Long-term reversal in commodity futures: Apply the same loser-minus-winner rule (past 32-month return, monthly rebalancing, long the bottom quarter and short the top quarter) to commodity futures: CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F and TT=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's long-term loser-minus-winner rule needs only past prices, so it can be applied directly to the listed commodity futures. Commodity reversal is a different asset class from the country-index entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last non-NaN close in each calendar month of the history window. Use the current month and the month exactly 32 calendar months earlier (33 month-end observations inclusive). The 700-session window covers this, but the oldest month in the window may be partial; only its last close is needed. Break ties in formation return by ticker name so the result is deterministic. Exclude a market if either price is missing or not positive. Every rebalance returns the full target weights, with zeros for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-ltr-richards-1997 --match yes` (or `--match no --note "..."`)
