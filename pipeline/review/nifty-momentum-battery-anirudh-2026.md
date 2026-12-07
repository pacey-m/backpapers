# One-Line Long/Short Momentum Rule on Indian Equities (`nifty-momentum-battery-anirudh-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: How Much of a Backtested Strategy's Profit Is Signal? A Robustness Battery on a One-Line Momentum Rule (K Sai Anirudh, 2026). https://doi.org/10.2139/ssrn.7719778
- Found by: ssrn (`doi:10.2139/ssrn.7719778`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's main subject is a robustness method, but it is built around a tradable long/short momentum rule on the NIFTY 50 index that daily prices can express. The rule's parameters are not reported, so this is a low-confidence test: a standard time-series momentum rule on the iShares MSCI India ETF.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 20-session return of INDA closes. At the first decision with enough history, open a position according to the sign. After that, return 'no change' unless the sign differs from the current position's side. If the return is exactly 0, keep the current position (or stay flat if there is none). Weights are only +1, -1 or 0 before warm-up.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review nifty-momentum-battery-anirudh-2026 --match yes` (or `--match no --note "..."`)
