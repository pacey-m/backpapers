# VIX-Scaled Short-Term Reversal (Liquidity Provision) (`vix-scaled-reversal-nagel-2012`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Evaporating Liquidity (Stefan Nagel, 2012). https://doi.org/10.1093/rfs/hhs066
- Found by: openalex (`doi:10.1093/rfs/hhs066`); text used: abstract only (open-access PDF: HTTP 403 for http://www.nber.org/papers/w17653.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes short-term reversal as a liquidity-provision proxy whose expected return rises with the VIX. This can be tested as a long-short reversal on S&P 500 stocks with exposure scaled by the VIX level, using only daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekly rebalancing on the last session of each week. Normalise by the sum of absolute deviations of the stocks that have a full 5-session history. ^VIX is a signal only and must have weight 0. If the VIX is missing on the decision date, use the last available value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-scaled-reversal-nagel-2012 --match yes` (or `--match no --note "..."`)
