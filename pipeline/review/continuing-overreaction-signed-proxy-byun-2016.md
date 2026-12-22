# Continuing Overreaction Long-Short (sign-weighted proxy) (`continuing-overreaction-signed-proxy-byun-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Continuing Overreaction and Stock Return Predictability (Suk Joon Byun, Sonya S. Lim, Sang Hyun Yun, 2016). https://doi.org/10.1017/s0022109016000594
- Found by: openalex (`doi:10.1017/s0022109016000594`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The paper's signal is a weighted average of signed volume, and volume is unavailable, so I test a price-only proxy (recency-weighted signs of daily returns) as a long-short S&P 500 strategy, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only closes for the S&P 500 members on each decision date. Compute the sign of pct_change over the last 250 returns. Weights are np.arange(1,251) with the most recent day getting 250. Drop columns with NaNs in the window. Decile size is floor(n/10), at least 1. Ties are broken by the ranking order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review continuing-overreaction-signed-proxy-byun-2016 --match yes` (or `--match no --note "..."`)
