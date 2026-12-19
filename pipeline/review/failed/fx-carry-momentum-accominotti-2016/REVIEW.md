# G10 Currency Carry Strategy (Interwar Technical Trading Rules) (`fx-carry-momentum-accominotti-2016`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's two technical strategies, currency carry and currency momentum, can be tested directly on G10 currency pairs with the engine's forex data and interest-rate differences. Only the abstract was available, so details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's per-pair interest-rate difference (base minus quote). Total absolute weight must be 1.0. Pairs with USD as base: long currency X means short that pair. If rate data are missing for a date, hold prior weights.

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
      `python -m pipeline review fx-carry-momentum-accominotti-2016 --match yes` (or `--match no --note "..."`)
