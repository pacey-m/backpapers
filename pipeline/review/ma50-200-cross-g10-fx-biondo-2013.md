# 50/200-Day SMA Crossover Long/Short on G10 Currency Pairs (`ma50-200-cross-g10-fx-biondo-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Are Random Trading Strategies More Successful than Technical Ones? (Alessio Emanuele Biondo, Alessandro Pluchino, Andrea Rapisarda, Dirk Helbing, 2013). https://doi.org/10.1371/journal.pone.0068344
- Found by: openalex (`doi:10.1371/journal.pone.0068344#ma-crossover-on-g10-currency-pairs`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA crossover on G10 currency pairs: Long/short 50/200-weekday SMA crossover on EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD, USD_CHF, equal-weighted, daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a technical moving-average strategy compared to random trading. Applied here to G10 currency pairs, it is a distinct asset-class version from the main entry, and is implementable with daily FX prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight 0 until 200 weekday closes are available. Daily rebalance; sign of SMA50 minus SMA200 per pair; equal weight 1/6 each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma50-200-cross-g10-fx-biondo-2013 --match yes` (or `--match no --note "..."`)
