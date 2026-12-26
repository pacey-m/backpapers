# Low-Beta minus High-Beta S&P 500 Stocks (`lowbeta-longshort-oyedeko-2023`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Moderating Effect of Tactical Asset Allocation on the Risk-Return Relationship in the Nigerian Stock Market (Yusuf Olatunji Oyedeko, Olusola Segun Kolawole, Regina Samson, Olena Voloshyna, 2023). https://doi.org/10.33146/2307-9878-2023-2(100)-83-91
- Found by: openalex (`doi:10.33146/2307-9878-2023-2(100)-83-91#low-beta-long-short-stocks`); text used: open-access PDF (https://doi.org/10.33146/2307-9878-2023-2(100)-83-91), read in memory, references and proofs removed (4,989 characters)
- One of several strategies in this paper: Low-beta long-short stocks: The paper estimates a negative price of market risk. Each month, go long the lowest-beta fifth and short the highest-beta fifth of S&P 500 members, with beta estimated from 252 daily returns against SPY.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports a negative cross-sectional price of market risk, which can be tested as a long low-beta, short high-beta portfolio using only daily prices of S&P 500 members and SPY. The test is a loose proxy because the paper studies Nigerian stocks and does not itself build this portfolio.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 253 rows of the price frame and do not forward-fill missing prices; drop any member with a NaN in that window. Compute returns only after this filter. If SPY has fewer than 253 closes or zero return variance, return all zeros. Use ddof=1 for both covariance and variance. Break beta ties by ticker in alphabetical order (sort by ticker first, then use a stable sort on beta). Exclude SPY from the candidate columns. Members without a position, including former members, must get zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lowbeta-longshort-oyedeko-2023 --match yes` (or `--match no --note "..."`)
