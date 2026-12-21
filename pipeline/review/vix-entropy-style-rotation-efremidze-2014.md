# VIX Entropy Style Rotation between Large-Cap Value and Growth (`vix-entropy-style-rotation-efremidze-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Using VIX Entropy Indicators for Style Rotation Timing (Levan Efremidze, James A. DiLellio, Darrol J. Stanley, 2014). https://doi.org/10.3905/joi.2014.23.3.130
- Found by: openalex (`doi:10.3905/joi.2014.23.3.130`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes rotating between large-cap value and growth using entropy of VIX. Daily prices of value/growth ETFs and ^VIX are free, so a rule can be implemented with assumed details.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Sample entropy: SampEn = -ln(A/B), where B counts template pairs of length m=2 within Chebyshev distance r and A counts pairs of length 3, excluding self-matches. Return 0 if A or B is 0 or treat as missing. Compute month-end entropy values using only the history window available (up to about 700 sessions: 250 for the window plus 12 months of earlier month-ends is about 4 years, so the 12 prior month-ends may be partially unavailable). If fewer than 13 values exist, use the available prior values with a minimum of 6, otherwise stay flat. ^VIX weight is always 0. Use a downsampled or vectorised implementation for speed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-entropy-style-rotation-efremidze-2014 --match yes` (or `--match no --note "..."`)
