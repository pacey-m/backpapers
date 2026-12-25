# Commodity Futures Basis Carry (Premium-Sign Rule) (`commodity-basis-carry-fama-1984`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Forward and spot exchange rates (Eugene F. Fama, 1984). https://doi.org/10.1016/0304-3932(84)90046-1
- Found by: openalex (`doi:10.1016/0304-3932(84)90046-1#commodity-futures-basis-carry`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures basis carry: The same premium-sign idea applied to commodities: monthly, go long commodity futures with a positive annualised roll yield and short those with a negative one, in equal weights with 100% gross exposure. Instruments: CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F, TT=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The premium-sign rule carries over directly to commodity futures: the engine supplies each market's roll yield, and daily settlement prices cover all the listed contracts. It trades a different asset class from the currency entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's annualised roll yield for each front symbol; do not compute it from back-adjusted price levels. Treat NaN as no position and compute N after excluding those. Every rebalance returns a full weight set, with zeros for excluded markets. No price history is needed beyond what the roll yield requires.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-basis-carry-fama-1984 --match yes` (or `--match no --note "..."`)
