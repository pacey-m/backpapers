# Post-Put-Sale Drift in Large Firms' Stock (`put-sales-timing-jenter-2011`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Security Issue Timing: What Do Managers Know, and When Do They Know It? (Dirk Jenter, Katharina Lewellen, Jerold B. Warner, 2011). https://doi.org/10.1111/j.1540-6261.2010.01638.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2010.01638.x`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.2010.01638.x)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the announcement of a put option sale on a company's own stock, which needs corporate event data (issuer, date, size) that no free daily price series provides. The abstract describes only an event-study result, not a tradable rule that prices alone could reproduce.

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
      `python -m pipeline review put-sales-timing-jenter-2011 --match yes` (or `--match no --note "..."`)
