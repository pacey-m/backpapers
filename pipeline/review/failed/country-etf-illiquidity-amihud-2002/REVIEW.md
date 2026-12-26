# Illiquidity Premium Across Country ETFs (`country-etf-illiquidity-amihud-2002`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Illiquidity and stock returns: cross-section and time-series effects (Yakov Amihud, 2002). https://doi.org/10.1016/s1386-4181(01)00024-6
- Found by: openalex (`doi:10.1016/s1386-4181(01)00024-6#illiquidity-sort-across-country-etfs`); text used: abstract only (open-access PDF: GET https://archive.nyu.edu/bitstream/2451/26706/2/FIN-00-041.pdf failed: HTTP Error 503: Service Temporarily Unavailable)
- One of several strategies in this paper: Illiquidity sort across country ETFs: Each month, rank long-running iShares country ETFs (for example EWJ, EWG, EWU, EWC, EWA, EWH, EWS, EWL, EWP, EWI, EWQ, EWD, EWN, EWK, EWO, EWW, EWZ, EWY, EWT, EWM, EZA) by their 12-month average of absolute daily return over dollar volume, using one-day bars with volume (rebalance I). Go long the most illiquid third and short the most liquid third in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Amihud's illiquidity measure needs only daily returns and dollar volume, which the one-day bars of the intraday mode provide for US-listed country ETFs. Sorting countries rather than individual stocks is a loose but testable extension with its own instruments.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use rebalance 'I' with one-day bars and a single decision time 'close'. Detect the first session of a month by comparing the month of the current bar with that of the previous bar; then drop the current bar from the signal window. 253 closes are needed for 252 returns; if fewer bars are available, use what there is, subject to the 200 valid-day minimum. Return 'no change' on all other days, so there is no position until the first month start with enough history. If the bars are not split-adjusted, the 35% filter removes the split-day return (for example EWJ's 2016 reverse split); close x volume is unaffected by splits as long as both are on the same basis. Do not multiply volume by a dividend-adjusted price if a raw close is available. Guard against floating-point gross exposure slightly above 2 (for example scale each weight by 0.999999).

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: EWK: no trades on 14 session(s), first 2022-11-25

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-etf-illiquidity-amihud-2002 --match yes` (or `--match no --note "..."`)
