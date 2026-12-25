# Levy Relative Strength: Price over 27-Week Average (`relative-strength-levy-1967`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RELATIVE STRENGTH AS A CRITERION FOR INVESTMENT SELECTION (Robert A. Levy, 1967). https://doi.org/10.1111/j.1540-6261.1967.tb00295.x
- Found by: openalex (`doi:10.2307/2326004`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Levy's relative-strength rule needs only weekly closing prices of individual stocks, so it can be tested on point-in-time S&P 500 members. Only the citation was available, so the parameters come from the widely documented version of the rule and from our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Read the current books from the existing positions: a positive weight is in the long book, a negative weight is in the short book. Do not rebuild them from history. Build weekly closes from the last session of each calendar week in the data passed in, with the decision date as the latest one. Do not forward-fill over missing weekly closes; a stock missing any of the 27 is ineligible. Compare rank (1..N) directly with 0.80*N and 0.20*N: a long is kept if rank <= 0.80*N, a short is kept if rank > 0.20*N. If a book holds more than n names because N shrank, do not trim it. A held stock that has left the index or lacks data gets weight 0. Return the full target weights every week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relative-strength-levy-1967 --match yes` (or `--match no --note "..."`)
