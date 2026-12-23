# 12-1 Momentum Decile Long-Short on S&P 500 (IC-based test signal) (`ic-momentum-12-1-decile-naidu-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: How Much Data Does an Information Coefficient Need? The Sampling Distribution of a Cross-Sectional IC, and Why Breadth Does Not Buy Precision (Himal Naidu, 2026). https://doi.org/10.2139/ssrn.7672859
- Found by: ssrn (`doi:10.2139/ssrn.7672859`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly about the sampling distribution of an information coefficient, but its worked signal is 12-1 momentum on US stocks. That can be traded as a long-short decile portfolio on point-in-time S&P 500 members, so I implemented it from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional offsets on each stock's closes: P[-22]/P[-253]-1 (21 sessions back and 252 sessions back relative to the decision-date close at P[-1]). Require non-NaN at both points. Use at least 1 stock per leg: n = max(1, round(0.1*N)). The first decision needs about 253 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ic-momentum-12-1-decile-naidu-2026 --match yes` (or `--match no --note "..."`)
