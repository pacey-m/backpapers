# FIFA World Cup Effect: Short the US Market During the Tournament Window (`worldcup-short-spy-kaplanski-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Exploitable Predictable Irrationality: The FIFA World Cup Effect on the U.S. Stock Market (Guy Kaplanski, Haim Levy, 2010). https://doi.org/10.1017/s0022109010000153
- Found by: openalex (`doi:10.1017/s0022109010000153`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar rule: short the US market during the World Cup effect period. It needs only daily index prices and the tournament dates, so I implemented it with assumed window boundaries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The abstract reports an average US market return of -2.58% over the World Cup effect period, against +1.21% for all periods of the same length. This is not an annualised Sharpe ratio.

## Notes from extraction to coding
Use the hard-coded window list. Compute the window start as the date 10 sessions before the first match date, using the session index of the available history. Return weight -1.0 for SPY inside a window and 0 otherwise. The window ends on the final date inclusive.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review worldcup-short-spy-kaplanski-2010 --match yes` (or `--match no --note "..."`)
