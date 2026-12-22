# Country ETF Long-Run Reversal (Overconfidence Long-Short) (`country-etf-ltr-ls-overconfidence-daniel-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Overconfident Investors, Predictable Returns, and Excessive Trading (Kent Daniel, David A. Hirshleifer, 2015). https://doi.org/10.1257/jep.29.4.61
- Found by: openalex (`doi:10.1257/jep.29.4.61#country-etf-long-run-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Country ETF long-run reversal: Monthly, long the 3 developed-country ETFs with the worst past ~2-year return and short the 3 with the best, using country ETFs (EWJ, EWG, EWU, EWA, EWC, EWQ, EWP, EWI, EWS, EWH) and testing the overconfidence-implied long-run reversal.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The overconfidence-implied long-run reversal can be tested directly with month-end prices of 10 developed-country ETFs. It uses a country-level reversal signal rather than the main entry's stock-level momentum, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are +0.30 for each of the 3 worst-return ETFs and -0.30 for each of the 3 best-return ETFs. If fewer than 6 ETFs have data, hold cash. Use month-end sessions for rebalancing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-etf-ltr-ls-overconfidence-daniel-2015 --match yes` (or `--match no --note "..."`)
