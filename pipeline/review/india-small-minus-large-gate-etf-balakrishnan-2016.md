# India Small-Cap vs Broad India ETF Spread with Relative Momentum Gate (`india-small-minus-large-gate-etf-balakrishnan-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Size, Value, and Momentum Effects in Stock Returns: Evidence from India (A. Balakrishnan, 2016). https://doi.org/10.1177/0972262916628929
- Found by: openalex (`doi:10.1177/0972262916628929#india-small-minus-large-etf-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: India small minus large ETF spread: Monthly: long SMIN (India small-cap ETF) and short INDA when SMIN's 6-month return exceeds INDA's, otherwise flat; this tests the size effect in the Indian market.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's size effect in India can be tested with the India small-cap ETF (SMIN) against the broad India ETF (INDA), using a 6-month relative-strength gate on daily ETF prices. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
126 sessions approximates 6 months. If either ETF lacks 126 sessions of history, return zero weights. Weights are +0.5 SMIN / -0.5 INDA when gated on, otherwise 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-small-minus-large-gate-etf-balakrishnan-2016 --match yes` (or `--match no --note "..."`)
