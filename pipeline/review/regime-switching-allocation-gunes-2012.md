# Two-Regime Mean-Variance Allocation across Seven Market Portfolios (`regime-switching-allocation-gunes-2012`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding Carry Trade Risks Using Bayesian Methods: A Comparison with Other Portfolio Risks from Currency, Commodity and Stock Markets (Gunes, Damla, 2012). https://doi.org/10.7916/d87m0fzb
- Found by: openalex (`doi:10.7916/d87m0fzb#markov-switching-mean-variance-allocation`); text used: full text (https://academiccommons.columbia.edu/doi/10.7916/D8JH3T7C/download), read in memory, references and proofs removed (30,916 characters)
- One of several strategies in this paper: Markov-switching mean-variance allocation: A two-state multivariate normal Markov-switching model on weekly returns of carry, S&P 500, momentum, HML, gold, dollar index and delta carry portfolios, re-estimated yearly on all past data. Each week the state-weighted expected returns and covariance feed a mean-variance optimiser with weights summing to one (reported Sharpe 1.25).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' weekly allocation uses seven portfolios that cannot be built together: the two carry portfolios need interest rates, while momentum and HML need individual stocks, and the engine cannot combine the two. A five-portfolio version would be an allocation the authors never tested, and their G10 carry trade is already a separate entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.25, annual return: 0.0493, annual vol: 0.0394
- Where: Table 4.14, full sample row (out-of-sample 1993-2010): two-state model with seven input portfolios.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules drop momentum and HML as data-forced. Stocks and ETFs form one market, so all seven can be built: long-short momentum and HML from S&P 500 members, SPY, GLD, UUP, and currency ETFs for both carry baskets. Losing some minor currencies is a much smaller change than removing two heavily weighted portfolios. (the paper: "focusing on the seven factors that had positive weights in our preliminary analysis")
- Rules allow trading after 104 weekly observations, labelled our choice. The paper's data start in 1987 and its first out-of-sample estimation is for 1993, about six years (roughly 312 weeks) of history. Require that much before trading; more than three years of backtest still remain. (the paper: "MS model parameters every year from 1993 to 2010")

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-switching-allocation-gunes-2012 --match yes` (or `--match no --note "..."`)
