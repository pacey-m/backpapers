# Cross-Sectional 12-1 Momentum Long-Short (India momentum effect, tested on S&P 500) (`momentum-sizemom-balakrishnan-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Size, Value, and Momentum Effects in Stock Returns: Evidence from India (A. Balakrishnan, 2016). https://doi.org/10.1177/0972262916628929
- Found by: openalex (`doi:10.1177/0972262916628929`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes size, value and momentum effects in Indian stocks. Only the momentum leg can be built from daily prices, so it is tested as a long-short cross-sectional rule on point-in-time S&P 500 members as a proxy for the Indian market.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights must sum to about 0 with gross 2. Use month-end rows of the price window. Drop NaN columns before ranking. If fewer than 50 stocks are valid, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-sizemom-balakrishnan-2016 --match yes` (or `--match no --note "..."`)
