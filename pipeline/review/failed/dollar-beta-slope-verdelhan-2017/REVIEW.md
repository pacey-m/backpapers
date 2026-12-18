# Dollar Beta Slope Factor in G10 Currencies (`dollar-beta-slope-verdelhan-2017`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: The Share of Systematic Variation in Bilateral Exchange Rates (Adrien Verdelhan, 2017). https://doi.org/10.1111/jofi.12587
- Found by: openalex (`doi:10.1111/jofi.12587`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes sorting currencies by their dollar betas and going long high-beta and short low-beta currencies (slope factor). This can be built from daily G10 currency pairs, although the details are my assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns of the pair prices. Betas are slopes from regressing each currency's USD-value return on the equal-weighted average of all nine USD-value returns (the factor includes the currency itself). Pair weight = +w for base-USD-quote pairs (EUR, GBP, AUD, NZD) when long the foreign currency, and -w for USD_xxx pairs when long the foreign currency. Rebalance on the last weekday of each month. Needs at least 260 daily observations; return zero weights until then.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dollar-beta-slope-verdelhan-2017 --match yes` (or `--match no --note "..."`)
