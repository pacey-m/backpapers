# Pivot Point Bounce with Money Flow Ratio on SOXL/SOXS (`pivot-bounce-mfr-soxl-soxs-han-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: FHAT Technical Note #095: Pivot Point Bounce Strategy: A Case Study of SOXL and SOXS on December 18, 2026 (韩英善, 2026). https://doi.org/10.5281/zenodo.25467175
- Found by: openalex (`doi:10.5281/zenodo.25467175`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an intraday pivot-level bounce rule on SOXL/SOXS confirmed by a money-flow ratio, which can be built from 1-minute price and volume bars. It is implemented from the abstract only, with every detail assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute SOXS signals from SOXL's pivot levels and MFR. Skip the MFR condition when the denominator is zero (treat the ratio as very large). Use only sessions with a complete prior day. Positions must be flat at the 15:45 decision.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pivot-bounce-mfr-soxl-soxs-han-2026 --match yes` (or `--match no --note "..."`)
