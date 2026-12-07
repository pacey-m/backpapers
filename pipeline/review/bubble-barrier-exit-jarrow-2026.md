# Riding a Bubble: Exit at a Bubble-Magnitude Barrier (`bubble-barrier-exit-jarrow-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Riding a bubble: a study of market-timing trading strategies (Robert A. Jarrow, Simon Sai Man Kwok, 2026). https://doi.org/10.1080/14697688.2026.2757149
- Found by: openalex (`doi:10.1080/14697688.2026.2757149`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/14697688.2026.2757149?needAccess=true)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a tradable market-timing rule: hold a stock while a bubble is present and sell when the bubble's size reaches a preset barrier. Both a price-based bubble test (volatility growing faster than linearly in the price level) and a bubble-size proxy can be computed from daily closes. Only the abstract is available, so every detail below is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Warm-up needs 21 + 252 = 273 sessions for the bubble test and 200 for the SMA, so about 275 sessions in total. While a sleeve's signal is not yet computable, keep that sleeve INVESTED. On the first decision, return the full weights (0.20 for each sleeve). If any sigma_s is zero or not finite, drop that observation from the regression. Keep each sleeve's state (INVESTED/OUT) persistently across calls, or rebuild it deterministically by replaying the rules over the available history. Return 'no change' only when no sleeve's state flips.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bubble-barrier-exit-jarrow-2026 --match yes` (or `--match no --note "..."`)
