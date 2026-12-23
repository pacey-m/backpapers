# G10 Currency Carry plus Momentum Composite (`fx-carry-momentum-combo-sialm-2024`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Currency Management by International Fixed‐Income Mutual Funds (Clemens Sialm, Qifei Zhu, 2024). https://doi.org/10.1111/jofi.13381
- Found by: openalex (`doi:10.1111/jofi.13381`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it names currency momentum and carry as the return-enhancing motives behind funds' currency forward positions. A G10 FX carry-plus-momentum long-short strategy is a faithful, testable implementation of those two signals.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Currency orientation: long currency vs USD = long pair for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and short pair for USD_xxx pairs. Carry for a base-currency pair is the engine's pair rate difference; for USD_xxx it is minus that difference. Break rank ties by pair order. Return weights only on month-end sessions, and use zero weights until 260 days of history are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-carry-momentum-combo-sialm-2024 --match yes` (or `--match no --note "..."`)
