# Summer Low-Volatility Country ETF Rotation (`summer-lowvol-country-etf-fiore-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A Tale of Two Anomalies: Higher Returns of Low‐Risk Stocks and Return Seasonality (Christopher Fiore, Atanu Saha, 2015). https://doi.org/10.1111/fire.12066
- Found by: openalex (`doi:10.1111/fire.12066#summer-low-beta-country-etfs`); text used: abstract only (no open full text)
- One of several strategies in this paper: Summer low-beta country ETFs: Monthly, long low-volatility country ETFs (EWJ, EWU, EWG, EEM etc.) in May-October and long the higher-volatility ones in November-April.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes switching between low-risk and higher-risk stocks by season; this can be tested on country ETFs ranked by trailing volatility, as a long-only seasonal rotation in country equity ETFs, with a different signal and universe from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision uses the calendar month of the next session: if the decision date is in April-September, hold low-vol; if in October-March, hold high-vol. Skip ETFs with insufficient history. Weights sum to 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review summer-lowvol-country-etf-fiore-2015 --match yes` (or `--match no --note "..."`)
