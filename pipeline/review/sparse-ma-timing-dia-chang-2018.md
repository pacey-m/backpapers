# Sparse Long-Window Moving Average Timing on the Dow (DIA) (`sparse-ma-timing-dia-chang-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Long Run Returns Predictability and Volatility with Moving Averages (Chia‐Lin Chang, Jukka Ilomäki, Hannu Laurila, Michael J. McAleer, 2018). https://doi.org/10.3390/risks6040105
- Found by: openalex (`doi:10.3390/risks6040105`); text used: open-access PDF (https://www.mdpi.com/2227-9091/6/4/105/pdf?version=1537609933), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core rule is a long/cash moving-average timing rule on the DJIA that uses only prices, so it can be tested with DIA. The engine only sees about 700 sessions, so the paper's 800-day window has to shrink to about 600.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional indexing on the DIA close series: idx = [-1, -23, -45, ..., -1-22*27] (28 points). Return the target weight (1.0 or 0.0) every day. Return 0 if history is shorter than 595 sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sparse-ma-timing-dia-chang-2018 --match yes` (or `--match no --note "..."`)
