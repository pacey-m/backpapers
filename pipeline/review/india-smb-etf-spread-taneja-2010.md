# India Size Factor (Small minus Large) ETF Spread (`india-smb-etf-spread-taneja-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Revisiting Fama French Three-Factor Model in Indian Stock Market (Yash Pal Taneja, 2010). https://doi.org/10.1177/097226291001400403
- Found by: openalex (`doi:10.1177/097226291001400403`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests CAPM against the Fama-French model on Indian stocks and gives no trading rule. Its size factor (small minus big) can still be traded as a long-short ETF spread on Indian small caps versus the broad Indian market, so I implemented that from the abstract only, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant weights +0.5/-0.5 recomputed at each month-end. Skip the first decision if either ETF lacks a price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-smb-etf-spread-taneja-2010 --match yes` (or `--match no --note "..."`)
