# Left-Tail Fear Proxy Market Timing (VIX x SKEW) (`fear-proxy-timing-bollerslev-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Tail risk premia and return predictability (Tim Bollerslev, Viktor Todorov, Lai Xu, 2015). https://doi.org/10.1016/j.jfineco.2015.02.010
- Found by: openalex (`doi:10.1016/j.jfineco.2015.02.010`); text used: open-access PDF (https://pure.au.dk/ws/files/83672762/rp14_49.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's left-jump-tail measure needs S&P 500 option surfaces, which are not available. A loose daily proxy from ^VIX and ^SKEW can drive the paper's finding that a high fear component predicts higher subsequent market returns, so it is implemented as a long-or-cash timing rule with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only closes up to and including the decision date. The rolling 21-day average of P needs the previous 500 sessions of history (about 521 sessions in total, within the 700-session window). If SKEW is missing for a day, drop that day. If S or T cannot be computed, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fear-proxy-timing-bollerslev-2015 --match yes` (or `--match no --note "..."`)
