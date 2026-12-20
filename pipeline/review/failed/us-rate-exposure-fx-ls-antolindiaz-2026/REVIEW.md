# Currency Exposure to U.S. Rate Shocks, Long-Short (proxy) (`us-rate-exposure-fx-ls-antolindiaz-2026`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: U.S. Interest Rate Surprises and Currency Returns (Juan Antolín-Díaz, Gino Cenedese, Shangqi Han, Lucio Sarno, 2026). https://doi.org/10.1093/rfs/hhag109
- Found by: openalex (`doi:10.1093/rfs/hhag109`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhag109/74821258/hhag109.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes long-short G10 currency portfolios sorted on an exposure index built from currency characteristics. The shock identification needs intraday rate data, so a daily-price and carry proxy of the index is tested instead.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's carry (rate difference) field per pair. For USD_xxx pairs the foreign-currency carry is the negative of the pair's base-minus-quote difference; for xxx_USD pairs it is the pair's difference as given. Skip the decision date if fewer than 260 days of history are available. Flip signs for the USD_xxx pairs when converting currency weights to pair weights.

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
      `python -m pipeline review us-rate-exposure-fx-ls-antolindiaz-2026 --match yes` (or `--match no --note "..."`)
