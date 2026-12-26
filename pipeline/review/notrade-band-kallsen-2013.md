# Cost-Aware No-Trade Band Around the Optimal Position (Futures) (`notrade-band-kallsen-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolio Optimization under Small Transaction Costs: a Convex Duality Approach (Jan Kallsen, Li, Shen, 2013). https://doi.org/10.48550/arxiv.1309.3479
- Found by: openalex (`arxiv:1309.3479`); text used: arXiv HTML (https://arxiv.org/html/1309.3479), references and proofs removed (3,658 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mathematical theory, but it gives an explicit trading policy: hold the frictionless optimal position and trade only when the holding leaves a band whose width depends on trading costs. With drift and volatility estimated from past daily prices, that policy can be tested on futures, although only as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
At least 252 + 126 + 126 + 1 = 505 closes are needed per market for a full 126-session holding path. pi starts at the 252nd return, eta needs 126 further sessions, and the path needs another 126. This fits within the roughly 700-session history window.

Compute pi, eta and delta as full rolling series, then run the clipping loop over the last 126 sessions only.

Apply the clip on pi before computing eta.

Back-adjusted prices are used only through returns. Handle missing values market by market (drop NaNs before computing returns). A market that lacks data gets h = 0 and does not count as changed.

The cost value eps is a fixed constant in the band formula only. The engine charges the actual trading costs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review notrade-band-kallsen-2013 --match yes` (or `--match no --note "..."`)
