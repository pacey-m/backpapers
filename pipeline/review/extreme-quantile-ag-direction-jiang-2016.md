# Extreme-Quantile Directional Continuation in Agricultural Futures (`extreme-quantile-ag-direction-jiang-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Spillovers and Directional Predictability with a Cross‐Quantilogram Analysis: The Case of U.S. and Chinese Agricultural Futures (Huayun Jiang, Jen‐Je Su, Neda Todorova, Eduardo Roca, 2016). https://doi.org/10.1002/fut.21779
- Found by: openalex (`doi:10.1002/fut.21779`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Chinese futures are not in the data, so the closest testable idea is directional predictability after extreme-quantile daily moves, applied to the four US agricultural futures markets named in the paper.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns on the back-adjusted series. Skip a future if fewer than 500 prior returns are available. Percentiles use numpy percentile with linear interpolation. Signals are computed on the decision-date close, with the engine's next-close execution.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review extreme-quantile-ag-direction-jiang-2016 --match yes` (or `--match no --note "..."`)
