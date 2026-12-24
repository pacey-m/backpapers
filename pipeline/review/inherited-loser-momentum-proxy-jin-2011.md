# Inherited Losers: Momentum Decile Long-Short Proxy (`inherited-loser-momentum-proxy-jin-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Inheriting Losers (Li Jin, Anna D. Scherbina, 2011). https://doi.org/10.1093/rfs/hhq084
- Found by: openalex (`doi:10.1093/rfs/hhq084`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core idea is that stocks in the bottom momentum decile suffer extra selling pressure, so I implemented a price-only proxy: a long-short S&P 500 momentum strategy that emphasizes the loser leg.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last session of each month as the decision date. Skip the rebalance if fewer than 50 stocks have full history. Decile size is max(1, floor(N/10)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review inherited-loser-momentum-proxy-jin-2011 --match yes` (or `--match no --note "..."`)
