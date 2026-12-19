# Bitcoin Overreaction-Frequency Balance Signal (`overreaction-frequency-btc-caporale-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Bitcoin fluctuations and the frequency of price overreactions (Guglielmo Maria Caporale, Alex Plastun, Viktor Oliinyk, 2019). https://doi.org/10.1007/s11408-019-00332-5
- Found by: openalex (`doi:10.1007/s11408-019-00332-5`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11408-019-00332-5.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's regression links Bitcoin returns to the monthly counts of large positive and negative daily moves, which can be turned into a daily rule on BTC-USD. The paper gives no explicit trading rule, so the signal timing and the long/short mapping are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only history up to and including the decision date. Return 0 weight until at least 31 closes are available. Treat NaN returns as non-overreaction days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overreaction-frequency-btc-caporale-2019 --match yes` (or `--match no --note "..."`)
