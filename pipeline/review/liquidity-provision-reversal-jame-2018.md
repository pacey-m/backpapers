# Liquidity Provision Factor: Weekly Contrarian Long-Short (`liquidity-provision-reversal-jame-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Liquidity Provision and the Cross Section of Hedge Fund Returns (Russell E. Jame, 2018). https://doi.org/10.1287/mnsc.2016.2687
- Found by: openalex (`doi:10.1287/mnsc.2016.2687`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own hedge-fund data cannot be used, but its liquidity-provision factor is a short-term contrarian (reversal) strategy. That factor can be built from daily prices of S&P 500 members. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision on the last session of the week. Use the last 5 closes, i.e. close[t]/close[t-5]-1. Quintile size = floor(n/5), at least 1. Equal weights of 1/k on each leg. If fewer than 20 valid stocks, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquidity-provision-reversal-jame-2018 --match yes` (or `--match no --note "..."`)
