# Halloween Effect in 13 Developed Country Equity Markets (`halloween-13country-magnusson-2020`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Trick or treat? The Halloween effect in stock markets revisited (Gylfi Magnússon, 2020). https://doi.org/10.1108/mf-12-2019-0622
- Found by: openalex (`doi:10.1108/mf-12-2019-0622`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Halloween effect (hold stocks November to April, sit out May to October) can be tested directly with country ETFs on monthly closes. The paper's 13-country sample can be approximated with iShares country ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the calendar month of the decision date. Decisions in Oct to Mar hold equal weights of 1/13 each. Decisions in Apr to Sep hold cash. If an ETF has no price on a date, split the weight equally among those that do.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-13country-magnusson-2020 --match yes` (or `--match no --note "..."`)
