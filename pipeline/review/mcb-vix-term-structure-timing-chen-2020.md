# VIX Term-Structure (MCB) Timing of the S&P 500 (`mcb-vix-term-structure-timing-chen-2020`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Revisiting Fama–French’s asset pricing model with an MCB volatility risk factor (Xiaoying Chen, Nicholas Ray-Wang Gao, 2020). https://doi.org/10.1108/jrf-07-2019-0130
- Found by: openalex (`doi:10.1108/jrf-07-2019-0130`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a factor-pricing study, but its MCB factor (VIX3M/VIX spread over its 20-period moving average) is computable from free index closes. I turned it into a long/flat SPY timing rule from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align ^VIX, ^VIX3M and SPY on common sessions and forward-fill short gaps. Output no position (weight 0) until 20 ratio observations exist. Never give the index tickers a non-zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mcb-vix-term-structure-timing-chen-2020 --match yes` (or `--match no --note "..."`)
