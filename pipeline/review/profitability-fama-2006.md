# Operating Profitability in the Cross-Section of Stocks (`profitability-fama-2006`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Profitability, investment and average returns (Eugene F. Fama, Kenneth R. French, 2006). https://doi.org/10.1016/j.jfineco.2005.09.009
- Found by: openalex (`doi:10.1016/j.jfineco.2005.09.009`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal associated with this paper (profitability relative to book equity, alongside book-to-market and investment) is built from company accounting statements. Daily price data cannot compute or approximate it.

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
      `python -m pipeline review profitability-fama-2006 --match yes` (or `--match no --note "..."`)
