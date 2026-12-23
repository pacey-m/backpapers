# Open Gap plus Morning Breakout (Temporal Trading Functionalities) on Index ETFs (`gap-morning-breakout-etf-basdekidou-2016`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: IPO Trading with Short-term & Intraday Temporal Functionalities (Vasiliki Basdekidou, 2016). https://doi.org/10.4172/2151-6219.1000257
- Found by: openalex (`doi:10.4172/2151-6219.1000257`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It names on-open gap-ups, gap-downs and morning breakouts as timing rules. IPO data is not available, so these are implemented as an intraday gap plus morning-breakout rule on liquid ETFs, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The previous close is the last regular-session close of the prior day. Skip a day if data is missing. Decide at 10:30 on the bar that ends at 10:30, so there is no look-ahead. Fills occur one minute after the decision.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gap-morning-breakout-etf-basdekidou-2016 --match yes` (or `--match no --note "..."`)
