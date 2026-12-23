# Transitory Component of MAX Long-Short on S&P 500 Stocks (`transitory-max-ls-sp500-yara-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: New and Old Sorts: Implications for Asset Pricing (Fahiz Baba Yara, Martijn Boons, Andrea Tamoni, 2020). https://doi.org/10.1016/j.jfineco.2024.103808
- Found by: openalex (`doi:10.1016/j.jfineco.2024.103808`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes splitting a stock characteristic into persistent and transitory parts and sorting on each. This can be approximated with S&P 500 daily prices using the MAX (largest daily return) characteristic, so I implement a long-short sort on its transitory component.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 21-session blocks counted backwards from the decision date; 12 blocks need 252 sessions. Daily simple returns from adjusted closes. Quintile size is floor(n/5). Weights sum to +1 long and -1 short. Skip the rebalance if fewer than 50 stocks have full data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review transitory-max-ls-sp500-yara-2020 --match yes` (or `--match no --note "..."`)
