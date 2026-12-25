# Relative Mean Reversion across Commodity Futures (`commodity-relrev-balvers-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Mean Reversion across National Stock Markets and Parametric Contrarian Investment Strategies (Ronald J. Balvers, Yangru Wu, Erik Gilliland, 2000). https://doi.org/10.1111/0022-1082.00225
- Found by: openalex (`doi:10.1111/0022-1082.00225#commodity-futures-relative-mean-reversion`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures relative mean reversion: The same long-horizon relative-price reversion rule on commodity futures (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, KT=F, YO=F, CJ=F, TT=F): each month, buy those furthest below their usual level relative to the group average and short those furthest above.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's relative-price mean reversion signal needs only daily prices, so it can be applied to commodity futures. It trades a different asset class from the national stock index entry, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping the daily history by calendar month and taking the last row of each, after forward-filling; the decision date is the latest month-end. Use the last 33 such rows (about 675-700 sessions, so request the full history available). If fewer than 33 month-ends are available, return all-zero weights. A non-positive or missing price at any of the 33 month-ends makes that market ineligible. Compute the group average only over eligible markets. Do not use the roll yield.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-relrev-balvers-2000 --match yes` (or `--match no --note "..."`)
