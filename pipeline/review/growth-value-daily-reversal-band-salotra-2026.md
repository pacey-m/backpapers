# Daily Growth-Value Reversal with a No-Trade Band (Russell 1000 Style ETFs) (`growth-value-daily-reversal-band-salotra-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262#daily-growth-value-reversal-with-no-trade-band`); text used: abstract only (no open full text)
- One of several strategies in this paper: Daily growth-value reversal with no-trade band: A daily rule on IWF/IWD that switches toward the style that lagged over the previous day, i.e. it bets on negative persistence of the growth-value spread. It switches only when the spread exceeds a cost-based no-trade band; otherwise it keeps the current holding.
- Model: claude-opus-5-5
- Decision: replicate. The rule needs only daily prices of a growth and a value ETF, so it can be tested. It differs from the library's monthly inertia entries in both the sign of the signal (reversal, not continuation) and the horizon (daily, not monthly), so its returns should move differently. Only the abstract is available, so the band width, the signal window and the instrument choice are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last two closes in the history window to compute the returns. A full switch trades 2 units of NAV (sell 1, buy 1). 'No change' means returning the existing weights or the engine's no-change sentinel. Weights are always exactly {IWF: 1, IWD: 0} or {IWF: 0, IWD: 1}. If either return is NaN, return no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review growth-value-daily-reversal-band-salotra-2026 --match yes` (or `--match no --note "..."`)
