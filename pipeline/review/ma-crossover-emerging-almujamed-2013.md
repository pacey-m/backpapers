# 50/200-Day Moving-Average Crossover on Emerging Markets (`ma-crossover-emerging-almujamed-2013`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: An investigation of the role of technical analysis in Kuwait (Hesham I. Almujamed, Suzanne G. M. Fifield, David Power, 2013). https://doi.org/10.1108/17554171311308959
- Found by: openalex (`doi:10.1108/17554171311308959`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an interview survey, but its abstract names the moving-average rule as the main technical tool used in Kuwait, so a standard version of that rule can be tested. No long-history Kuwait ETF exists on Yahoo, so an emerging-market ETF stands in; confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the signal on the day's close and let the engine fill at the next session's close. Hold cash (weight 0) until 200 closes are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-crossover-emerging-almujamed-2013 --match yes` (or `--match no --note "..."`)
