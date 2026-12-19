# Good Carry: Vol-Adjusted G10 Carry Excluding AUD and JPY (`good-carry-g10-bekaert-2018`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Good Carry, Bad Carry (Geert Bekaert, George Panayotov, 2018). https://doi.org/10.1017/s0022109019000887
- Found by: openalex (`doi:10.1017/s0022109019000887`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a G10 carry trade that avoids the typical AUD and JPY carry currencies. A volatility-adjusted carry rule on G10 pairs without AUD and JPY approximates it and runs on the engine's forex data. The two unsupported pairs are fixed by writing them as CHF_NOK and CHF_SEK.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Pair names follow the engine convention (BASE_QUOTE). Direction is set by the sign of the engine's rate difference for each pair. Skip pairs without enough history. If fewer than 3 qualify, hold fewer positions at 1/3 each.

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
      `python -m pipeline review good-carry-g10-bekaert-2018 --match yes` (or `--match no --note "..."`)
