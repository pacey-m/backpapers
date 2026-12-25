# Mimicking the Stock Portfolios of Members of Congress (`congress-portfolios-eggers-2013`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Capitol Losses: The Mediocre Performance of Congressional Stock Portfolios (Andrew C. Eggers, Jens Hainmueller, 2013). https://doi.org/10.1017/s0022381613000194
- Found by: openalex (`doi:10.1017/s0022381613000194`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The tradable idea is to copy the stock trades and holdings of members of Congress, which requires their financial disclosure filings. No free daily price series can stand in for that signal.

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
      `python -m pipeline review congress-portfolios-eggers-2013 --match yes` (or `--match no --note "..."`)
