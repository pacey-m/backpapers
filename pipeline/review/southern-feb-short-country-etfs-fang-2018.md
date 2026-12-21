# Southern Hemisphere February Short After Summer School Break (`southern-feb-short-country-etfs-fang-2018`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: School Holidays and Stock Market Seasonality (Lily H. Fang, Chunmei Lin, Yuping Shao, 2018). https://doi.org/10.1111/fima.12182
- Found by: openalex (`doi:10.1111/fima.12182#southern-hemisphere-post-summer-break-short`); text used: abstract only (no open full text)
- One of several strategies in this paper: Southern Hemisphere post-summer-break short: Short equally weighted country ETFs of Southern Hemisphere countries (EWA, EZA, EWZ) during February, the month after their long summer school break ends, and stay flat otherwise; rebalance monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's post-school-holiday effect can be tested in the Southern Hemisphere, where the long summer break ends in late January/February, using liquid country ETFs. This is a short-only February calendar rule that differs from the main entry, which is September in the US.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision date is the last NYSE session of each month. Month = calendar month of that decision date. If the month is January, return weights of -1/3 for each of EWA, EZA and EWZ. If the month is February, return all zeros. For other months, return zeros. The January-end position is held implicitly because the weights are re-sent only at month-ends; February-end is the exit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review southern-feb-short-country-etfs-fang-2018 --match yes` (or `--match no --note "..."`)
