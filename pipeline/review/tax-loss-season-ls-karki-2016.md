# Tax-Loss Seasonality: Year-End Losers Minus Winners (`tax-loss-season-ls-karki-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Explaining Stock Returns in Nepal: Application of Single and Multi-factor models (Dipesh Karki, Binam Ghimire, 2016). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html
- Found by: openalex (`title:explaining stock returns in nepal application of single and multi factor models`); text used: abstract only (open-access PDF: HTTP 403 for https://rgu-repository.worktribe.com/file/2439900/1/KARKI%202016%20Explaining%20stock%20returns)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes factor models (market, size, value) and a fiscal-year-end tax-loss seasonality. The most tradable reading is a tax-loss seasonal long-short on S&P 500 stocks, with the Fama-French value and size spreads as separate entries. Nepalese stocks cannot be traded, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Months with no active position return an empty/no-change target of zero weights. If fewer than 50 members have the needed history, skip that year. Treat the last session of the prior December as the base price. A rebalance on the December month-end should return the previous weights unchanged (stocks that left the index can be handled by dropping them).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tax-loss-season-ls-karki-2016 --match yes` (or `--match no --note "..."`)
