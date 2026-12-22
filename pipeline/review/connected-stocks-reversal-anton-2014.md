# Connected-Stock Cross-Reversal via Shared Mutual Fund Ownership (`connected-stocks-reversal-anton-2014`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Connected Stocks (Miguel Angel Anton, Christopher Polk, 2014). https://doi.org/10.1111/jofi.12149
- Found by: openalex (`doi:10.1111/jofi.12149`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the degree of shared ownership between stocks by active mutual funds, which needs fund holdings data (13F / mutual fund portfolio disclosures). No free daily price series can provide it, even approximately.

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
      `python -m pipeline review connected-stocks-reversal-anton-2014 --match yes` (or `--match no --note "..."`)
