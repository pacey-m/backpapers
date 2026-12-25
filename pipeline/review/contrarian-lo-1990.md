# Weekly Cross-Sectional Contrarian (Lo-MacKinlay) (`contrarian-lo-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: When are Contrarian Profits Due to Stock Market Overreaction? (Andrew W. Lo, A. Craig MacKinlay, 1990). https://doi.org/10.3386/w2977
- Found by: openalex (`doi:10.3386/w2977`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w2977)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract points to the well-known weekly contrarian portfolio, which buys last week's relative losers and sells last week's relative winners. It needs only past prices and can be run on S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use W rebalancing. The previous week's close is the last session of the prior calendar (ISO) week in the price window, not simply five rows back, so holiday weeks are handled. Do not forward-fill missing prices to create returns. Restrict to the columns that are members on the decision date, excluding any non-finite return. The two sides are normalised separately; since s_i sums to zero by construction, this equals dividing by half the sum of |s_i|. Guard against floating-point gross exposure slightly above 2, for example by multiplying the weights by 0.999999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review contrarian-lo-1990 --match yes` (or `--match no --note "..."`)
