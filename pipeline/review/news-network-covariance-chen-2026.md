# Portfolio Optimization with News-Network Covariance (`news-network-covariance-chen-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Snapshots of Portfolio Optimization with Covariance from News-Derived Information Networks (Derived from original PMR research written by Zihan Chen, Andrew Chin, and Yuyu Fan using AI and an editor, 2026). https://doi.org/10.3905/snp.2026.jfds.019
- Found by: openalex (`doi:10.3905/snp.2026.jfds.019`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The core input is a covariance estimate informed by networks of firm relationships extracted from news text, which cannot be built or approximated from daily prices. Testing only the return-based covariance would test the paper's baseline, not its idea.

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
      `python -m pipeline review news-network-covariance-chen-2026 --match yes` (or `--match no --note "..."`)
