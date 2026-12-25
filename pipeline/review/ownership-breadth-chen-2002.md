# Change in Breadth of Mutual Fund Ownership (`ownership-breadth-chen-2002`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Breadth of ownership and stock returns (Joseph S. Chen, Harrison G. Hong, Jeremy C. Stein, 2002). https://doi.org/10.1016/s0304-405x(02)00223-4
- Found by: openalex (`doi:10.1016/s0304-405x(02)00223-4`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/papers/w8151.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the quarterly change in the number of mutual funds holding each stock. This needs fund holdings data, which daily price series cannot provide or reasonably approximate.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ownership-breadth-chen-2002 --match yes` (or `--match no --note "..."`)
