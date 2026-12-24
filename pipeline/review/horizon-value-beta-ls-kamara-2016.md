# Intermediate-Horizon Value-Beta Long-Short (`horizon-value-beta-ls-kamara-2016`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Horizon Pricing (Avraham Kamara, Robert A. Korajczyk, Xiaoxia Lou, Ronnie Sadka, 2016). https://doi.org/10.1017/s0022109016000685
- Found by: openalex (`doi:10.1017/s0022109016000685`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says value risk is priced at intermediate horizons, so I tested a long-short portfolio of S&P 500 stocks sorted on intermediate-horizon exposure to a price-based value factor. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing data in the window. Sample the 21-session returns at the same dates for stocks and factor. If fewer than 50 stocks qualify, hold the prior weights. Weights for IWD and IWF are always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review horizon-value-beta-ls-kamara-2016 --match yes` (or `--match no --note "..."`)
