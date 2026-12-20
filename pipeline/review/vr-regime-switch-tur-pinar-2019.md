# Variance-Ratio Regime Switch on Turkey (Adaptive Market Hypothesis) (`vr-regime-switch-tur-pinar-2019`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Adaptive Market Hypothesis (Pınar, F., Zeliha, 2019). https://doi.org/10.35808/ijeba/333
- Found by: openalex (`doi:10.35808/ijeba/333`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper only tests market efficiency with rolling variance-ratio and BDS tests and gives no trading rule. Its practical implication is to time the market when predictability appears, so I turned that into a variance-ratio regime rule on a Turkey ETF, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 501 sessions are available, hold cash. Use log returns. Overlapping 5-day returns are rolling sums of the daily log returns. Use sample variance with ddof=1 for both variances.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vr-regime-switch-tur-pinar-2019 --match yes` (or `--match no --note "..."`)
