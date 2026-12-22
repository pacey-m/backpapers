# 1-200 Moving-Average Rule on Multi-Asset Futures, Inverse-Vol Weights (`ma1-200-riskweighted-futures-lekovic-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Evidence for and Against the Validity of Efficient Market Hypothesis (Milјan Leković, 2018). https://doi.org/10.2478/ethemes-2018-0022
- Found by: openalex (`doi:10.2478/ethemes-2018-0022#1-200-moving-average-rule-on-futures`); text used: open-access PDF (https://content.sciendo.com/downloadpdf/journals/ethemes/56/3/article-p369.pdf), read in memory
- One of several strategies in this paper: 1-200 moving-average rule on futures: Brock-style rule on multi-asset futures (ES, ZN, GC, CL, 6E and similar). Go long when the close is above its 200-day average and short when below, with equal risk weights. Daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 1-200 moving-average rule from the paper's weak-form tests can be built on CME futures settlement prices across several asset classes. It is long/short and risk-weighted, so it differs from the main entry. It is close to some existing multi-asset 200-day futures entries, which I flag in the deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the price index from daily returns (cumprod of 1+r) for the SMA and comparison, not from raw adjusted levels, since back-adjusted prices can be near zero or negative. The 200-session SMA needs about 200 sessions of warm-up. Do not trade if fewer than 200 sessions exist for a market. Cap and renormalise once, then scale to 1.5 gross, which keeps sum abs <= 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma1-200-riskweighted-futures-lekovic-2018 --match yes` (or `--match no --note "..."`)
