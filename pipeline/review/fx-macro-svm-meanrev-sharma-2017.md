# Currency Basket Mean Reversion with SVM Macro Forecasts (`fx-macro-svm-meanrev-sharma-2017`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Using Macroeconomic Forecasts to Improve Mean Reverting Trading Strategies (Yash Sharma, 2017). https://arxiv.org/abs/1705.08022
- Found by: arxiv (`arxiv:1705.08022#mean-reversion-with-macroeconomic-forecast-signals`); text used: full text (https://arxiv.org/pdf/1705.08022), read in memory, references and proofs removed (872 characters)
- One of several strategies in this paper: Mean reversion with macroeconomic forecast signals: The same four-currency basket, with the z-score signal combined with monthly SVM forecasts of the direction of the S&P 500, the federal funds rate and the 10-year Treasury yield (weights optimised for APR), rebalanced daily. The SVM was trained on Haver Analytics data from 1995 to 2008 with features the paper does not specify.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal that sets this strategy apart is a set of SVM direction forecasts whose features, kernel and parameters are not given, trained on Haver Analytics data from 1995 to 2008, so it cannot be rebuilt. Dropping the forecasts would leave only the main entry's mean-reversion rule, and another stand-in signal would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.297, annual return: 0.040573, annual vol: None
- Where: Figure 4 (optimal signal weighting results), four-currency basket, 2008 to mid-2014, described in the text as including transaction costs. Table 1 gives an APR of 4.112% without costs. The mean-reversion-only run in Figure 3 has a higher Sharpe ratio (1.559). The weights were optimised on the evaluation period itself.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-macro-svm-meanrev-sharma-2017 --match yes` (or `--match no --note "..."`)
