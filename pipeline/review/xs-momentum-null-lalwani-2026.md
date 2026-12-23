# Cross-Sectional Momentum Re-test (Indian null-results catalogue) (`xs-momentum-null-lalwani-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Beat the Drift, Not Zero: A Catalogue of Null Results for End-of-Day Trading Signals on the National Stock Exchange of India (Abhishek Lalwani, 2026). https://doi.org/10.5281/zenodo.25542745
- Found by: openalex (`doi:10.5281/zenodo.25542745`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract only, the one concrete signal is cross-sectional momentum, which the paper tests on Indian equities. It is implementable as a long-short portfolio on point-in-time S&P 500 members. The other families need data the engine does not have: participant positioning, open interest, delivery data and earnings.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positions of about 10% of members per side (at least 5 per side). Skip stocks with fewer than 253 sessions of history. The history is capped at about 700 sessions, which is enough for the 252-session lookback.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review xs-momentum-null-lalwani-2026 --match yes` (or `--match no --note "..."`)
