# Markov-Switching Regime Timing of the S&P 500 (`markov-switching-delatorre-2018`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Using Markov-Switching models in Italian, British, U.S. and Mexican equity portfolios: a performance test (Oscar Valdemar De la Torre-Torres, Evaristo Galeana Figueroa, José Álvarez‐García, 2018). https://doi.org/10.1285/i20705948v11n2p489
- Found by: openalex (`doi:10.1285/i20705948v11n2p489`); text used: full text (https://ese-journals.unisalento.it/index.php/ejasa/article/download/18688/16752), read in memory, references and proofs removed (3,038 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and back-test a weekly switch between an equity index and a risk-free asset, driven by a two-regime Markov-switching model. The US version can be built with SPY, T-bills and S&P 500 closes, but the estimation history starts in 2015 rather than 1963, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.090538, annual vol: 0.08397
- Where: Table of simulated portfolio results (p. 500), panel a 'Mean ret.' and panel b 'Return Std. Dev.', U.S.A. with 0% commission. With 0.35% commission plus tax the figures are 7.72% and 8.40%. The paper does not state how they are annualised and gives no Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 497)
- Rule 2: found in the paper (Section 3.1, p. 497; Section 2.1 step 1, p. 494); our own choice: Minimum of 150 weekly returns; history starts in 2015 because of our data.
- Rule 3: found in the paper (Section 2.1, p. 494); our own choice: Numerical estimation routine.
- Rule 4: found in the paper (Section 2.1 step 2, p. 494); our own choice: Crisis regime identified by the larger standard deviation, as the paper's numbering is inconsistent.
- Rule 5: found in the paper (Section 2.1 step 3, p. 494); our own choice: BIL as the risk-free asset; the expected share of weeks out of the market is our estimate.
- Rule 6: found in the paper (Section 2.1 step 4b, p. 495)

## Notes from extraction to coding
Implement the model with numpy only, using EM (Baum-Welch / Hamilton filter with Kim smoother). Parameters are mu1, mu2, sigma1, sigma2, p11 and p22. The initial state probabilities can be the smoothed probabilities of the first observation from the previous EM iteration.

Use a few fixed, deterministic starting points, for example a low and a high variance of 0.5x and 2x the sample variance, combined with p11 = p22 in {0.9, 0.95}, plus one start that splits the observations by the size of |return - mean|. Keep the solution with the highest log-likelihood.

Floor each regime variance at a small fraction of the sample variance (for example 5%) to avoid degenerate one-observation regimes. Iterate until the log-likelihood gain is below 1e-8, with at most about 500 iterations. Scale returns (for example by 100) for numerical stability.

Label the regimes after fitting: crisis is the larger sigma. At the last observation the smoothed probability equals the filtered one.

Weekly closes come from grouping the history passed in by calendar week and taking the last available close. Drop missing ^GSPC values. Count the 150 minimum in weekly returns. Before it is reached, return all zero weights. A probability of exactly 0.5 means SPY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review markov-switching-delatorre-2018 --match yes` (or `--match no --note "..."`)
