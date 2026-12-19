# Ramadan Window Long in Emerging Markets (Karachi Ramadan Effect) (`ramadan-kse-khan-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The calendar anomalies on performance and volatility of stock market: the effects of Ramadan on Karachi Stock Exchange (Kalimullah Khan, Muhammad Ali Nasir, Matteo Rossi, 2016). https://doi.org/10.1504/gber.2017.080775
- Found by: openalex (`doi:10.1504/gber.2017.080775`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Ramadan calendar effect on the Karachi stock market (slightly positive returns, lower volatility). This can be tested as a long-only holding window using hard-coded Ramadan dates, with an emerging-market ETF as the proxy for Pakistan.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the Ramadan windows listed in the rules. Dates are approximate and may differ by a day from local moon sighting. A window starting on a non-session day uses the next session. Return weight 1.0 for EEM inside a window, otherwise 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-kse-khan-2016 --match yes` (or `--match no --note "..."`)
