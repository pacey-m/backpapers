# Cross-sectional Common-Break Window Return Forecast, Long-Short (`break-window-cs-ls-smith-2020`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Break Risk (Simon C. Smith, Allan Timmermann, 2020). https://doi.org/10.1093/rfs/hhaa084
- Found by: openalex (`doi:10.1093/rfs/hhaa084`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes pooling the cross-section of stocks to detect common breaks and then forecasting returns on the post-break window, and I can approximate that with S&P 500 daily closes as a long-short rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise the break scan with cumulative sums over the (days x stocks) return matrix. Drop stocks with NaNs in the window. If fewer than 50 stocks remain, return no change. The decile size is at least 5 names per side.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review break-window-cs-ls-smith-2020 --match yes` (or `--match no --note "..."`)
