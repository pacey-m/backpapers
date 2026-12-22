# Betting Against Beta: Rank-Weighted Beta-Neutral S&P 500 Stocks (`bab-rankweighted-sp500-frazzini-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Betting against beta (Andrea Frazzini, Lasse Heje Pedersen, 2013). https://doi.org/10.1016/j.jfineco.2013.10.005
- Found by: openalex (`doi:10.1016/j.jfineco.2013.10.005`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X13002675/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The BAB factor can be built from daily prices of S&P 500 members (point-in-time) with SPY as the market proxy: rank stocks on estimated beta, go long low beta and short high beta, and scale the legs to be beta-neutral.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Include SPY in the data but force its weight to 0. Skip stocks with fewer than ~240 valid returns in the window. If BL or BH is not positive, hold the previous weights or go to cash. Compute weights from the data available on the decision date only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bab-rankweighted-sp500-frazzini-2013 --match yes` (or `--match no --note "..."`)
