# G10 FX Carry Trade (forward bias, order-flow paper) (`carry-orderflow-breedon-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Carry Trades, Order Flow, and the Forward Bias Puzzle (Francis Breedon, Dagfinn Rime, Paolo Vitale, 2016). https://doi.org/10.1111/jmcb.12328
- Found by: openalex (`doi:10.1111/jmcb.12328`); text used: abstract only (open-access PDF: GET https://biopen.bi.no/bi-xmlui/bitstream/11250/2405230/1/Rime%20JMCB%202016.pdf failed: <urlopen error [Errno -2] Name or service not known>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its order-flow decomposition needs FX order-flow data that is not free, but the carry trade it studies can be tested directly with G10 pairs and their interest-rate differences. I implemented that as a low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Each currency's relative rate vs USD: for XXX_USD pairs it is the rate difference; for USD_XXX pairs it is the negative of the difference. Convert the currency-level long/short selection into pair weights: long XXX_USD = +1/3, short XXX_USD = -1/3, long XXX in USD_XXX = -1/3, short = +1/3. Skip the rebalance if any rate is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-orderflow-breedon-2016 --match yes` (or `--match no --note "..."`)
