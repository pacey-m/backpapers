# Momentum Winners Against a Beta-Matched Benchmark of Other Momentum Deciles (`beta-matched-momentum-spread-alonso-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Low Risk, Momentum and the Choice of Benchmark (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.25396173
- Found by: openalex (`doi:10.5281/zenodo.25396173`); text used: full text (https://zenodo.org/records/25396174/files/Low_Risk_Momentum_and_the_Choice_of_Benchmark.pdf), read in memory, references and proofs removed (10,133 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main traded portfolio (past winners against a long-only mix of the other momentum deciles with matched prior beta) needs only prices and can be built on S&P 500 stocks. The 120-month beta window and value weighting have to be changed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0989, annual vol: None
- Where: Table 2, row 'Rolling', 1947-2025: annualised arithmetic mean of the winner-minus-rolling-benchmark spread (120-month betas, value-weighted French deciles), gross of costs. The paper reports no Sharpe ratio or volatility.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, Portfolios and information dates); our own choice: S&P 500 members as the stock universe
- Rule 2: found in the paper (Section 3.3, Portfolios and information dates)
- Rule 3: found in the paper (Section 3.3, Portfolios and information dates); our own choice: equal-count deciles and equal weights within deciles
- Rule 4: found in the paper (Section 3.3, Portfolios and information dates); our own choice: rebuilding past decile returns from current members, at daily frequency
- Rule 5: found in the paper (Section 3.3, Portfolios and information dates); our own choice: daily returns over the available history and the 200-observation minimum, replacing the 120 monthly returns
- Rule 6: found in the paper (Section 3.3, Portfolios and information dates)
- Rule 7: found in the paper (Proposition 3.2)
- Rule 8: found in the paper (Section 3.3, after Proposition 3.2)

## Notes from extraction to coding
Columns include SPY alongside the members: exclude SPY from all ranking and decile averages. Month-ends are the last available session of each calendar month in the history; the decision date is month-end m. Formation at an earlier month-end s uses close(s-1)/close(s-12) - 1 (month-end indices) and requires closes at s-12, s-1 and s. Its membership applies to the daily returns of the sessions after s up to and including the next month-end. Skip missing daily returns in the decile mean (nanmean), without forward-filling across gaps. Rank ties can be broken by column order (stable sort), and np.array_split on the sorted names gives the ten groups. Use all usable formation months in the window (about 11 at the first decision in early 2018, more later). Count the 200-observation minimum on days where SPY and all ten decile returns are finite. For vertices, use a tolerance of about 1e-12 for b_i = b*. Pairs require strictly b_i < b* - tol and b_j > b* + tol. When b10 is outside the range, the single endpoint decile gets all the benchmark weight. Scale all weights by 0.9999 so that floating-point rounding cannot push gross exposure above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review beta-matched-momentum-spread-alonso-2026 --match yes` (or `--match no --note "..."`)
