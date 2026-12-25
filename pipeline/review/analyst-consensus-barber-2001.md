# Long-Short on Analysts' Consensus Recommendations (`analyst-consensus-barber-2001`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Can Investors Profit from the Prophets? Security Analyst Recommendations and Stock Returns (Brad M. Barber, Reuven Lehavy, Maureen F. McNichols, Brett Trueman, 2001). https://doi.org/10.1111/0022-1082.00336
- Found by: openalex (`doi:10.1111/0022-1082.00336`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The only signal is the sell-side analysts' consensus recommendation and its changes. No free daily price series carries it or approximates it.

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
      `python -m pipeline review analyst-consensus-barber-2001 --match yes` (or `--match no --note "..."`)
