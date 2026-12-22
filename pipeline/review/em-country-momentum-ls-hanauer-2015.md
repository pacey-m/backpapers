# Emerging Market Country ETF Momentum, Long-Short (`em-country-momentum-ls-hanauer-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Size, Value, and Momentum in Emerging Market Stock Returns: Integrated or Segmented Pricing? (Matthias Xaver Hanauer, Martin Linhart, 2015). https://doi.org/10.1111/ajfs.12086
- Found by: openalex (`doi:10.1111/ajfs.12086`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its momentum premium across emerging markets can be approximated with a long-short 12-1 momentum rule on liquid emerging-market country ETFs. Value and size cannot be built from daily prices alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip ETFs lacking enough history at a given date. Require at least 8 valid ETFs; otherwise hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review em-country-momentum-ls-hanauer-2015 --match yes` (or `--match no --note "..."`)
