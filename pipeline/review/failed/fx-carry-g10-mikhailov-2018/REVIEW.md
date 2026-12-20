# G10 Currency Carry Trade (Funding vs Investment Currencies) (`fx-carry-g10-mikhailov-2018`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: THE YIELD OF THE CARRY TRADE STRATEGY (A. Yu. Mikhailov, 2018). https://doi.org/10.26794/2587-5671-2018-22-3-52-63
- Found by: openalex (`doi:10.26794/2587-5671-2018-22-3-52-63`); text used: abstract only (open-access PDF: GET https://financetp.fa.ru/jour/article/download/658/491 failed: <urlopen error timed out>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a G10 FX carry trade (borrow low-rate currencies, invest in high-rate ones), which the forex engine supports directly using interest-rate differences. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
USD leg: the currency ranked as USD has no pair, so it contributes no position; weights are still computed per currency (+/-1/6 each, i.e. 0.5/3). Pair weight for XXX_USD = currency weight; for USD_XXX = minus the currency weight. If USD is among the top or bottom 3, its weight is dropped (net USD exposure remains unhedged).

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
      `python -m pipeline review fx-carry-g10-mikhailov-2018 --match yes` (or `--match no --note "..."`)
