# Kalman-Filtered Expected Return Timing on SPY (`kalman-expected-return-timing-rytchkov-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Filtering Out Expected Dividends and Expected Returns (Oleg Rytchkov, 2012). https://doi.org/10.1142/s2010139212500127
- Found by: openalex (`doi:10.1142/s2010139212500127`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's dividend-based Kalman filter cannot be run with adjusted closes alone, but its return-only core, filtering a latent expected return from realized returns, can be run as a loose timing proxy on SPY. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last session of each month for month-end prices. Standard scalar Kalman filter: predict P = 0.95^2*P + 0.006^2, then update with the observation r_t, using H=1 and observation variance 0.045^2. Because r_t = mu_{t-1}+e_t, apply the update at each step with the predicted mu before innovation. Use the demeaned state x = mu - m. Return 0 weight if there is not enough data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review kalman-expected-return-timing-rytchkov-2012 --match yes` (or `--match no --note "..."`)
