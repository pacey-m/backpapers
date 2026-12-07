# Treasury Duration Timing with the Bond-Stock Beta (`bond-beta-timing-leombroni-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Risk and Return in Government Bonds (Matteo Leombroni, Carolin E. Pflueger, Aditya Sunderam, 2026). https://doi.org/10.2139/ssrn.7697798
- Found by: ssrn (`doi:10.2139/ssrn.7697798`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly an asset-pricing study, but its central claim gives a testable rule: Treasury term premia are higher when bonds' beta to the stock market is high. That beta can be computed from free daily prices, so we test a duration-timing rule (long-duration Treasuries when the TLT-SPY beta is positive, short Treasuries otherwise) as a low-confidence proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change on adjusted closes and drop the first NaN. Use exactly the last 252 return observations up to and including the decision date. If fewer than 252 returns are available, or the variance of SPY returns is zero, hold SHY at 1.0. SPY must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bond-beta-timing-leombroni-2026 --match yes` (or `--match no --note "..."`)
