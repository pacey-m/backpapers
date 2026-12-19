# G10 Currency Value and Momentum Blend (`g10-fx-value-mom-blend-asness-2013`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#g10-currency-value-momentum-blend`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 currency value-momentum blend: Monthly cross-sectional long-short on G10 currency pairs using a 50/50 blend of 12-month momentum and long-term reversal as the value proxy.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's currency value and momentum premia can be tested on G10 currency pairs with daily rates, using 12-month momentum and a 5-year reversal as the value proxy; the details are filled in from standard practice.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
History is capped at about 700 sessions, so use a 650-weekday reversal window for the value signal (instead of 5 years) and say so in logs. Rank on USD value of each currency (invert USD_xxx pairs). Convert currency weights into pair weights: long currency = long EUR_USD/GBP_USD/AUD_USD/NZD_USD, short USD_xxx pairs; short currency is the reverse. The USD leg is implicit. Return weights of +/-1/6 per currency (total long 0.5, short -0.5).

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
      `python -m pipeline review g10-fx-value-mom-blend-asness-2013 --match yes` (or `--match no --note "..."`)
