# Volatility-Scaled Moving-Average Crossover Trend on Futures (`ma-crossover-trend-levine-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Which Trend Is Your Friend? (Ari Levine, Lasse Heje Pedersen, 2016). https://doi.org/10.2469/faj.v72.n3.3
- Found by: openalex (`doi:10.2469/faj.v72.n3.3`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.2469/faj.v72.n3.3?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says moving-average crossovers and time-series momentum are equivalent trend filters, so a vol-scaled MA-crossover trend rule on a diversified futures basket can be tested with daily prices. Details come from standard CTA practice, since only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns from the back-adjusted futures series to build the synthetic index, not raw price levels. Skip markets lacking 64+ sessions of history on a given date and compute N over the markets available. Warm-up needs at least 64 sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-crossover-trend-levine-2016 --match yes` (or `--match no --note "..."`)
