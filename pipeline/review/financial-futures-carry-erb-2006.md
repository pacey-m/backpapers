# Term-Structure Carry in Bond, Equity-Index and Currency Futures (`financial-futures-carry-erb-2006`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Strategic and Tactical Value of Commodity Futures (Claude B. Erb, Campbell R. Harvey, 2006). https://doi.org/10.2469/faj.v62.n2.4084
- Found by: openalex (`doi:10.2469/faj.v62.n2.4084#term-structure-carry-in-bond-currency-and-equity-index-futur`); text used: abstract only (no open full text)
- One of several strategies in this paper: Term structure carry in bond, currency and equity-index futures: Each month, rank ZT=F, ZF=F, ZN=F, ZB=F, ES=F, NQ=F, RTY=F, YM=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F, 6M=F and 6N=F by roll yield within each asset class, going long the higher-yielding and short the lower-yielding markets.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The term-structure signal can be computed directly from the engine's futures roll yields. Applying it to bond, equity-index and currency futures trades different markets from the commodity main entry, although it is our extension of the paper's idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's annualised roll yield for each front-month ticker; do not derive it from the back-adjusted price levels. No price history or lookback is needed, so the first decision is the first month-end available. RTY=F may have a shorter history than the others; the n and k rule handles missing values. Guard against floating-point rounding pushing the sum of absolute weights above 2 (for example, scale by 2/gross if gross > 2).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review financial-futures-carry-erb-2006 --match yes` (or `--match no --note "..."`)
