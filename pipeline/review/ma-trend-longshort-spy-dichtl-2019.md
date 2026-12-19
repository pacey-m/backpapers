# S&P 500 Moving-Average Trend Rule (Long/Short) (`ma-trend-longshort-spy-dichtl-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Investing in the S&P 500 index: Can anything beat the buy‐and‐hold strategy? (Hubert Dichtl, 2019). https://doi.org/10.1002/rfe.1078
- Found by: openalex (`doi:10.1002/rfe.1078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it says technical-indicator rules (underreaction/overreaction) on the S&P 500 are the ones that beat buy-and-hold, so a standard long/short moving-average trend rule on SPY can be tested with daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return no change when the sign is unchanged. Use only closes up to and including the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-trend-longshort-spy-dichtl-2019 --match yes` (or `--match no --note "..."`)
