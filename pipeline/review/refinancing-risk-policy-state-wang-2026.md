# Refinancing Risk Premium Conditional on Monetary Policy State (`refinancing-risk-policy-state-wang-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Monetary Policy and Refinancing Risk: Evidence from the Corporate Bond Market (Anni Wang, Yifei Li, 2026). https://doi.org/10.2139/ssrn.7749819
- Found by: ssrn (`doi:10.2139/ssrn.7749819`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is each firm's refinancing risk, built from its debt maturity walls, cash holdings, leverage and bond-level returns. No free daily price series carries this, and ETFs cannot approximate firm-level maturity structure. Only the abstract was available.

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
      `python -m pipeline review refinancing-risk-policy-state-wang-2026 --match yes` (or `--match no --note "..."`)
