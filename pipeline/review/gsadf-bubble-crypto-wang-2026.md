# GSADF Explosive-Episode Filter on Bitcoin and Ethereum (`gsadf-bubble-crypto-wang-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Crypto Bubbles in a Maturing Market: Evidence from Bitcoin and Ethereum (Yuke Wang, 2026). https://doi.org/10.54254/2754-1169/2026.ab40136
- Found by: openalex (`doi:10.54254/2754-1169/2026.ab40136`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes explosive-bubble detection (GSADF) on Bitcoin and Ethereum daily prices. A bubble-momentum rule can be built from daily crypto closes. The LPPLS and sentiment parts need heavy fitting or external data, so only the GSADF-type signal is traded.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the ADF regression with numpy least squares and compute the t-stat of b from the OLS covariance. Skip start points with fewer than 40 observations. If a coin has fewer than 250 closes, its weight is 0. Weights are 0.5 each when on, never above 1 in total.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gsadf-bubble-crypto-wang-2026 --match yes` (or `--match no --note "..."`)
