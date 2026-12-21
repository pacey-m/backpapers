# Tax Expense Momentum (`tax-expense-momentum-thomas-2011`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Tax Expense Momentum (Jacob K. Kandathil Thomas, Frank Zhang, 2011). https://doi.org/10.1111/j.1475-679x.2011.00409.x
- Found by: openalex (`doi:10.1111/j.1475-679x.2011.00409.x`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1475-679X.2011.00409.x)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is seasonally differenced quarterly tax expense, which comes from accounting statements. No free daily price series provides it, even approximately.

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
      `python -m pipeline review tax-expense-momentum-thomas-2011 --match yes` (or `--match no --note "..."`)
