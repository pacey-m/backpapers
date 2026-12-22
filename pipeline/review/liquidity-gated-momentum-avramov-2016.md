# Momentum Gated by Aggregate Market Liquidity (`liquidity-gated-momentum-avramov-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Time-Varying Liquidity and Momentum Profits (Doron Avramov, Si Cheng, Allaudeen Hameed, 2016). https://doi.org/10.1017/s0022109016000764
- Found by: openalex (`doi:10.1017/s0022109016000764`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes stock momentum that pays off after liquid market states, which can be tested on S&P 500 members with a price-only liquidity proxy, since volume is not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the Roll estimator per stock with np.cov of r_t and r_{t-1} within the 21-day window (use the sample covariance of the 20 pairs). Skip stocks with NaNs in the relevant window. If fewer than 12 L values can be computed, hold no positions. Deciles: n = floor(N/10) stocks per side.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquidity-gated-momentum-avramov-2016 --match yes` (or `--match no --note "..."`)
