# Abnormal Relative Local Postings Long-Short (`local-posting-advantage-huang-2024`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Local information advantage and stock returns: Evidence from social media (Yuqin Huang, Feng Li, Tong Li, Tse‐Chun Lin, 2024). https://doi.org/10.1111/1911-3846.12935
- Found by: openalex (`doi:10.1111/1911-3846.12935`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/1911-3846.12935)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, abnormal relative postings by local versus nonlocal investors on stock message boards, requires text and posting-location data that no free daily price series can provide, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review local-posting-advantage-huang-2024 --match yes` (or `--match no --note "..."`)
