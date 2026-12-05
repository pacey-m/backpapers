# Recent 20-Day Low Support Bounce (`recent-low-support-zhang-2026`)

- Outcome: **published** on 2026-12-05 (AI-generated, unverified)
- Paper: Testing the Premises Behind Popular Technical-Analysis Scripts under Pre-Registration (Henry Zhang, 2026). https://arxiv.org/abs/2612.02302
- Found by: arxiv (`arxiv:2612.02302#recent-20-day-low-support`); text used: arXiv HTML (https://arxiv.org/html/2612.02302)
- One of several strategies in this paper: Recent 20-day low support: Daily, go long for one session any name trading within 2% of a 20-day low that was set recently.
- Model: claude-opus-5-5
- Decision: replicate. The recency-weighted support premise (buy names trading within 2% of a freshly set 20-day low, hold one session) needs only daily closes. It is a short-horizon buy-after-new-lows reversal signal, distinct from the main regression-channel entry, which requires a rising, well-fitted trend. It is implemented on the point-in-time S&P 500 instead of the paper's hand-picked large-cap list.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 1 reports only net session-weighted means for P4 (intended recency reading): -10.00 bps per session in discovery and -9.82 bps in validation on split-adjusted bars. No Sharpe ratio is given.

## Notes from extraction to coding
Compute on the last 20 rows of each column (today included). Use the position of the most recent minimum: k = 19 - (last index where close == min). Skip columns with NaN in those 20 closes or with fewer than 21 valid closes. Weight = min(1/N, 0.10) for each qualifying stock. Return an all-zero (cash) portfolio when no stock qualifies; do not return 'no change'. The first decision is simply the first date with enough history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review recent-low-support-zhang-2026 --match yes` (or `--match no --note "..."`)
