# G10 Currency Carry Trade (Hot-Money Proxy) (`g10-carry-hotmoney-gaulard-2012`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: The "hot money" phenomenon in Brazil (Mylène Gaulard, 2012). https://doi.org/10.1590/s0101-31572012000300002
- Found by: openalex (`doi:10.1590/s0101-31572012000300002`); text used: abstract only (open-access PDF: HTTP 403 for https://www.scielo.br/j/rep/a/n6yCHdm3YvgBKJLsjRczSfR/?lang=en&format=pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes Brazil as a destination for carry-trade flows driven by high interest rates. Brazilian real data is unavailable, so the closest testable idea is a G10 currency carry strategy, implemented with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Aggregate currency weights into pair weights. For BASE_USD pairs, the pair weight equals the currency weight. For USD_QUOTE pairs, the pair weight is minus the currency weight. If differentials are given as pair-level (base minus quote), convert to per-currency rates relative to USD as described in the rules. USD's rate is 0, so it can be ranked among the others. Check the sign convention against the engine's interest-rate data.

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
      `python -m pipeline review g10-carry-hotmoney-gaulard-2012 --match yes` (or `--match no --note "..."`)
