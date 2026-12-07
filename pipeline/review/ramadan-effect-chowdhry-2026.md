# Ramadan Effect in Turkey, Malaysia and Indonesia Equities (`ramadan-effect-chowdhry-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Did the Ramadan Effect Survive Its Own Discovery? Out-of-Sample Evidence from Turkey, Malaysia, Indonesia and the United States, 1990–2026 (Mohammad Azhan Chowdhry, 2026). https://doi.org/10.2139/ssrn.7706198
- Found by: ssrn (`doi:10.2139/ssrn.7706198`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The rule needs only daily index prices and a fixed Islamic calendar: buy before Ramadan starts and sell at the end of the month. The Turkey, Malaysia and Indonesia indices can be proxied by iShares country ETFs, and the Ramadan dates can be written into the code as a table.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the Ramadan table as (start_date, last_day) pairs. E = last weekday strictly before start_date: step back from start_date - 1 day while the day is Saturday or Sunday. X = last weekday on or before last_day. Compute n as the next weekday after the decision date t, using t + 1 day and skipping weekends. Return weights of 1/3 each when E <= n < X for any table row, otherwise zeros. Emit 'no change' when the target state (in or out) is the same as the previous decision, so there is no daily drift rebalancing. If the first decision date already falls inside a window, enter immediately. All three tickers have history since at least 2010, so no warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-effect-chowdhry-2026 --match yes` (or `--match no --note "..."`)
