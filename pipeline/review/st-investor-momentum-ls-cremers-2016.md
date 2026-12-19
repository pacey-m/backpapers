# Cross-Sectional Stock Momentum Long-Short (Short-Term-Trading Paper Baseline) (`st-investor-momentum-ls-cremers-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Short-Term Trading and Stock Return Anomalies: Momentum, Reversal, and Share Issuance (Martijn Cremers, Ankur Pareek, 2016). https://doi.org/10.1093/rof/rfu029
- Found by: openalex (`doi:10.1093/rof/rfu029`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core effect is momentum, with later reversal, in individual stocks. The short-term-investor duration split needs institutional holdings data, which we do not have. We therefore test the baseline cross-sectional momentum long-short on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the positional offsets 21 and 252 sessions back from the decision date. Decile size is max(1, floor(n/10)). If fewer than 30 stocks have valid data, return no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review st-investor-momentum-ls-cremers-2016 --match yes` (or `--match no --note "..."`)
