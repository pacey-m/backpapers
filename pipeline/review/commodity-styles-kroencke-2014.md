# Commodity Futures Style Composite: Carry, Momentum and Value (`commodity-styles-kroencke-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: International Diversification Benefits with Foreign Exchange Investment Styles (Tim Alexander Kroencke, Felix Schindler, Andreas Schrimpf, 2014). https://doi.org/10.1093/rof/rft047
- Found by: openalex (`doi:10.1093/rof/rft047#commodity-futures-carry-momentum-and-value-composite`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures carry, momentum and value composite: Applies the same equal mix of three long-short styles to commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F), rebalanced monthly. Carry ranks by roll yield, momentum by past 12-month return and value by long-term reversal, going long the top third and short the bottom third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Carry, momentum and value can all be computed from commodity futures settlement prices and roll yields. This applies the paper's three-style composite to a different asset class from the main FX entry. Only the abstract is available and it covers currencies, so the test is a loose extension.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: take the last available close in each calendar month of the history window (the decision date is the current month's last session), e.g. resample by month period and take the last non-NaN value. P(t-30) requires 31 monthly observations. If any price needed for a signal is missing (including any of the seven value anchor months, or a NaN close on the decision date), or the roll yield is NaN, exclude that market from that style only. Break ties deterministically by the order of the instruments list (stable sort). Longs and shorts cannot overlap because k = floor(N/3). On the first decision, simply apply the rules to whatever styles have at least 6 valid markets; a style without enough data contributes zero and the other styles keep their one-third weight (no renormalisation).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-styles-kroencke-2014 --match yes` (or `--match no --note "..."`)
