# January Effect in International Country ETFs (`january-effect-intl-country-etfs-patel-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The January Effect Anomaly Reexamined In Stock Returns (Jayen B. Patel, 2016). https://doi.org/10.19030/jabr.v32i1.9540
- Found by: openalex (`doi:10.19030/jabr.v32i1.9540`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a testable calendar effect (January returns of international stock markets). I implemented it from the abstract only, as a January-only long position in country ETFs, with the remaining details filled in by standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision: if the decision date's month is December, target equal weights; if January, target 0; otherwise keep the current weights. Instruments missing price data on a date should be dropped and the remaining ones re-weighted to 100%.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-intl-country-etfs-patel-2016 --match yes` (or `--match no --note "..."`)
