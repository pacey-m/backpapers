# G10 Carry Trade with a Liquidity-Stress Filter (`liquidity-stress-carry-abankwa-2021`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Measuring liquidity risk effects on carry trades across currencies and regimes (Samuel Abankwa, Lloyd P. Blenman, 2021). https://doi.org/10.1016/j.mulfin.2021.100683
- Found by: openalex (`doi:10.1016/j.mulfin.2021.100683`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1042444X21000074/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes G10 carry trades exposed to FX liquidity risk, with safe-haven currencies as insurance. I implemented a G10 carry portfolio that goes flat when a free realized-volatility stress proxy for liquidity is high.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Carry score sign: use the pair's interest-rate difference as given by the engine, such that a positive value means being long the pair earns net rollover. If the history is shorter than 260 weekdays, hold the carry weights without the filter. Use the 20-day vol percentile only when at least 120 observations of the rolling vol exist.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquidity-stress-carry-abankwa-2021 --match yes` (or `--match no --note "..."`)
