# Factor Timing by Economic-State Similarity with Significance Filter (`similarity-factor-timing-fotopoulos-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Factor Timing Portfolio Construction Based On Economic Similarity (ANGELOS FOTOPOULOS, 2026). https://doi.org/10.2139/ssrn.7798779
- Found by: ssrn (`doi:10.2139/ssrn.7798779`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a similarity-based forecast of factor returns with a significance test, giving long, short or flat positions. This can be approximated with daily prices of factor ETFs (relative to SPY) and price-based state variables.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only data available up to the decision date. Standardise the state variables over the window. If fewer than 30 candidate dates exist, or the window is too short for the 63-session variables, hold no positions. t = mean/(std/sqrt(max(2, n/21))). Net the SPY weight across all factors. Ignore NaNs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review similarity-factor-timing-fotopoulos-2026 --match yes` (or `--match no --note "..."`)
