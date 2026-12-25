# Order Backlog and Future Stock Returns (`order-backlog-rajgopal-2003`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Does the Stock Market Fully Appreciate the Implications of Leading Indicators for Future Earnings? Evidence from Order Backlog (Shivaram Rajgopal, Terry J. Shevlin, Mohan Venkatachalam, 2003). https://doi.org/10.1023/a:1027364031775
- Found by: openalex (`doi:10.1023/a:1027364031775`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each firm's order backlog scaled by assets, an accounting disclosure from company filings. No free daily price series can provide or approximate it.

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
      `python -m pipeline review order-backlog-rajgopal-2003 --match yes` (or `--match no --note "..."`)
