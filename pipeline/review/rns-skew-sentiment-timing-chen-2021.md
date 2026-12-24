# Risk-Neutral Skewness Timing Conditional on Pessimism (SKEW Proxy) (`rns-skew-sentiment-timing-chen-2021`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Investor sentiment, misreaction, and the skewness‐return relationship (Chin‐Ho Chen, 2021). https://doi.org/10.1002/fut.22215
- Found by: openalex (`doi:10.1002/fut.22215`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's exact signal (Bakshi risk-neutral skewness plus an adjusted put-call IV spread) needs option chains, but the CBOE SKEW index is a free Yahoo series that approximates risk-neutral skewness. A market-timing rule on SPY can be built from it, with a price-based proxy for pessimism-driven overreaction. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekly decisions. z-score uses the 250 most recent ^SKEW closes including the decision day (sample std). Drop days where ^SKEW is missing by forward-filling at most 3 sessions. Output weights SPY in {0,1} and ^SKEW 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rns-skew-sentiment-timing-chen-2021 --match yes` (or `--match no --note "..."`)
