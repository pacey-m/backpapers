# US Size Factor: Small Caps Minus Large Caps (`smb-etf-proxy-ding-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Post-Publication Decay of Classic Asset-Pricing Factors: An Updated International Replication through 2026 (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24852975
- Found by: openalex (`doi:10.5281/zenodo.24852975#size-factor-proxy-small-minus-big`); text used: full text (https://zenodo.org/records/24852976/files/manuscript.pdf), read in memory, references and proofs removed (2,225 characters)
- One of several strategies in this paper: Size factor proxy (small minus big): Each month, hold a dollar-neutral long IWM / short SPY position as an ETF proxy for SMB. The paper finds this factor is insignificant or negative in 2016-2026.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests the Fama-French size factor (SMB), a long small-cap, short large-cap portfolio, with the US as its first and baseline universe. Liquid US size and style ETFs can proxy it with daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0038, annual vol: None
- Where: Table 1, US SMB, post-publication window 1993-01 to 2026-09: annualised mean 0.38% a year (t = 0.23), gross. Table 3 gives -1.93% a year (t = -0.68) for 2016-2026. No Sharpe ratio is printed.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction); our own choice: The paper does not describe any trading rule beyond using the factor series; running it without any filter follows from that.
- Rule 2: found in the paper (Section 1, Introduction); our own choice: ETF proxies IWN and IWO and their equal weighting.
- Rule 3: found in the paper (Section 1, Introduction); our own choice: ETF proxies IWD and IWF, their equal weighting and 100% gross per leg.
- Rule 4: found in the paper (Section 2, Data); our own choice: Monthly reset of weights, inferred from the use of monthly factor returns.

## Notes from extraction to coding
Return the same four weights on every month-end call: IWN 0.5, IWO 0.5, IWD -0.5, IWF -0.5. Gross exposure is exactly 2.0, the engine's limit, so do not let rounding push it above. No lookback is needed; start at the first month-end available. If any of the four prices is missing on a decision date, return zero weights for all four so the spread never becomes one-sided.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review smb-etf-proxy-ding-2026 --match yes` (or `--match no --note "..."`)
