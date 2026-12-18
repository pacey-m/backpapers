# Earnings Drift After Low-Attention Announcements (`inattention-earnings-drift-irismetov-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Investor Inattention and Earnings Announcements, 2010–2025 (Sardor Irismetov, Mirjalol Umarov, 2026). https://doi.org/10.5281/zenodo.24591741
- Found by: openalex (`doi:10.5281/zenodo.24591741`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy sorts earnings announcements by a seasonal-random-walk SUE built from XBRL EPS, and by 8-K filing timestamps and Wikipedia attention. None of these can be derived from daily adjusted prices.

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
      `python -m pipeline review inattention-earnings-drift-irismetov-2026 --match yes` (or `--match no --note "..."`)
