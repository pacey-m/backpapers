# Friday Afternoon Equity-Short / Gold-Long Divergence (`friday-pm-equity-gold-divergence-hashimoto-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: SMT Formal Verification of Quantitative Execution Invariants and the Friday Afternoon Cross-Asset Exit Divergence: Microsoft Z3 Theorem Proving, Opening Range Compression Gates, and Pre-Weekend Equity vs. Safe-Haven Gold Asymmetry (Katsutoshi Hashimoto, 2026). https://doi.org/10.2139/ssrn.7684999
- Found by: ssrn (`doi:10.2139/ssrn.7684999`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Most of the paper is about software verification, but it also states a testable intraday effect: US equities drift down and gold drifts up after 11:00 ET on Fridays. This can be traded with 1-minute SPY and GLD bars. It is implemented from the abstract only, as a direct drift trade rather than the paper's trailing-stop adjustment.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify Friday with the session date's weekday (== 4) in US Eastern time. Decision times are '11:00' and 'close-1'. At 11:00 on a Friday return {SPY: -1.0, GLD: 1.0}. At close-1 on a Friday, and at all other decision times, return {SPY: 0.0, GLD: 0.0}. If the session is a half-day Friday that closes at 13:00, close-1 is 12:59, which is still after 11:00, so trade it normally. If a bar at 11:00 is missing, still submit the target.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-pm-equity-gold-divergence-hashimoto-2026 --match yes` (or `--match no --note "..."`)
