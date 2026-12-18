# UHNW Hedge Fund Allocation Economics under Retail Democratization (`uhnw-hedge-fund-access-scharping-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Democratized Alternatives and the UHNW Squeeze: Hedge Fund Allocation Economics (Oliver Scharping, 2026). https://doi.org/10.3905/jwm.2026.036
- Found by: openalex (`doi:10.3905/jwm.2026.036`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a qualitative study of hedge fund allocation economics based on Form ADV filings, fee loads and subscription-document tactics. It describes no trading signal that can be computed from free daily prices.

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
      `python -m pipeline review uhnw-hedge-fund-access-scharping-2026 --match yes` (or `--match no --note "..."`)
