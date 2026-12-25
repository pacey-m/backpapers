# Governance Index: Strong vs Weak Shareholder Rights (`governance-index-gompers-2003`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Corporate Governance and Equity Prices (Paul A. Gompers, Joy Ishii, Andrew Metrick, 2003). https://doi.org/10.1162/00335530360535162
- Found by: openalex (`doi:10.1162/00335530360535162`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The long-short signal is each firm's count of 24 corporate governance and takeover-defence provisions, taken from charters, bylaws and state law. No free daily price series can provide or approximate it.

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
      `python -m pipeline review governance-index-gompers-2003 --match yes` (or `--match no --note "..."`)
