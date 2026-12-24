# Customer-Base Concentration Change Long-Short (`customer-concentration-change-patatoukas-2011`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Customer-Base Concentration: Implications for Firm Performance and Capital Markets (Panos N. Patatoukas, 2011). https://doi.org/10.2308/accr-10198
- Found by: openalex (`doi:10.2308/accr-10198`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the yearly change in a supplier's customer-base concentration. It is built from the sales shares of each major customer in the firm's financial-statement segment disclosures. No free daily price series can supply or proxy that accounting data.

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
      `python -m pipeline review customer-concentration-change-patatoukas-2011 --match yes` (or `--match no --note "..."`)
