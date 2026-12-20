# Short the Crypto Basket on Mondays (`monday-short-coin-basket-mueller-2024`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Revisiting seasonality in cryptocurrencies (Lukas Mueller, 2024). https://doi.org/10.1016/j.frl.2024.105429
- Found by: openalex (`doi:10.1016/j.frl.2024.105429`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the Monday effect in the cross-section of coins is typically negative, which gives a testable calendar rule: short a basket of large coins on Mondays. Everything else is implemented from the abstract only, with assumptions listed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align timing so the short position earns the Monday UTC close-to-close return: a weight decided on the Sunday session is assumed to earn the next session's return (Monday). If the engine instead earns the same-day return, decide on Saturday and flatten on Sunday. All coins have data from 2017-11-09, so no lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-short-coin-basket-mueller-2024 --match yes` (or `--match no --note "..."`)
