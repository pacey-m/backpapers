# Daily Return-Sign Rule on Indian Equities (Autocorrelation Exploit) (`autocorr-sign-india-etf-elangovan-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Testing the market efficiency in Indian stock market: evidence from Bombay Stock Exchange broad market indices (Rajesh Elangovan, I Francis Gnanasekar, Satyanarayana Parayitam, 2022). https://doi.org/10.1108/jefas-04-2021-0040
- Found by: openalex (`doi:10.1108/jefas-04-2021-0040`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/JEFAS-04-2021-0040/full/pdf?title=testing-the-market-efficiency-in-indian-stock-market-evidence-from-bombay-stock-exchange-broad-market-indices)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper only tests for weak-form inefficiency (autocorrelation and runs tests) on BSE indices and gives no trading rule. The exploitable implication, serial dependence in daily returns, can be tested as a one-day return-sign rule on an Indian equity ETF using free daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On the first decision (no prior return) hold 0. If the return is exactly zero, return the previous target weight. Use the adjusted close series for returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review autocorr-sign-india-etf-elangovan-2022 --match yes` (or `--match no --note "..."`)
