# Variance-Forecast Timing of an Equity Index versus Cash (`ewma-var-timing-spy-escobar-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: When Does Stochastic Volatility Matter for Portfolio Choice? Volatility Information, Risk Premia, and the Value of Simple Policies (Marcos Escobar‐Anel, 2026). https://doi.org/10.3390/investment1010004
- Found by: openalex (`doi:10.3390/investment1010004`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The review is mainly about portfolio-choice theory, but its central practical object is a testable rule: time an equity-index-versus-cash allocation by scaling the equity share inversely to a conditional variance forecast. That rule needs only daily index prices. Only the abstract is available, so every detail is our assumption and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use all history available in the window (about 700 sessions). Initialise the EWMA with the mean squared return of the first 60 returns, then run the recursion forward through the decision date. If fewer than 60 returns are available, return weight 1.0. The reference variance is the mean of the EWMA series over its last 504 values, or over all values if fewer exist. Guard against division by zero by flooring the current variance at 1e-10. Return only {'SPY': w}.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ewma-var-timing-spy-escobar-2026 --match yes` (or `--match no --note "..."`)
