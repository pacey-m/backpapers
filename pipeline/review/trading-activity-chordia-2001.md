# Variability of Trading Activity and Stock Returns (`trading-activity-chordia-2001`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Trading activity and expected stock returns (Tarun Chordia, Avanidhar Subrahmanyam, V. Ravi Anshuman, 2001). https://doi.org/10.1016/s0304-405x(00)00080-5
- Found by: openalex (`doi:10.1016/s0304-405x(00)00080-5`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is built from the variability of each stock's dollar volume and share turnover. The point-in-time S&P 500 universe provides only daily closes, and intraday volume would require a hand-picked, survivorship-biased stock list.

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
      `python -m pipeline review trading-activity-chordia-2001 --match yes` (or `--match no --note "..."`)
