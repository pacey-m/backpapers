# Size Premium: Beta-Hedged Small-Cap Minus Large-Cap ETF Spread (`size-premium-profitability-shock-hou-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Resurrecting the Size Effect: Firm Size, Profitability Shocks, and Expected Stock Returns (Kewei Hou, Mathijs A. van Dijk, 2018). https://doi.org/10.1093/rfs/hhy104
- Found by: openalex (`doi:10.1093/rfs/hhy104`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a long-small, short-large size premium, which can be proxied with small-cap and large-cap ETFs, so I implemented a beta-hedged S&P 600 minus S&P 500 spread. The paper's profitability-shock adjustment needs accounting data and is not implemented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the data available up to and including the decision date. Weights: IJR = +0.5, IVV = -0.5*beta, with beta clipped to [0.5, 1.5]. Return no position if there are fewer than 252 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review size-premium-profitability-shock-hou-2018 --match yes` (or `--match no --note "..."`)
