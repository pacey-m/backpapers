# Country ETF Momentum Long-Short, Flat in January (`country-mom-skip-january-zaremba-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: The January seasonality and the performance of country-level value and momentum strategies (Adam Zaremba, 2015). https://doi.org/10.12775/cjfa.2015.024
- Found by: openalex (`doi:10.12775/cjfa.2015.024`); text used: open-access PDF (https://apcz.umk.pl/czasopisma/index.php/CJFA/article/download/CJFA.2015.024/7414), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The value strategies need accounting data, but the country momentum leg can be built from country ETF prices. The paper's seasonal finding (strong December, weak January) gives a simple rule: trade country momentum long-short and stay flat in January.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the most recent available sessions: month-end = last NYSE session of each month. Weights at the December month-end must be all zeros (flat). If fewer than 24 ETFs have the required 252 sessions of history, rank the available ones and use round(20% of N), at least 1 per side.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-mom-skip-january-zaremba-2015 --match yes` (or `--match no --note "..."`)
