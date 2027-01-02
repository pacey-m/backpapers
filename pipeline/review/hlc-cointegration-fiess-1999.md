# High-Low-Close Cointegration Forecast of the Dollar against the Mark and Yen (`hlc-cointegration-fiess-1999`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis in the Foreign Exchange Market: A Cointegration-Based Approach (Norbert M. Fiess, Ronald R. MacDonald, 1999). https://doi.org/10.17578/3-3-1
- Found by: openalex (`doi:10.17578/3-3-1`); text used: full text (https://doi.org/10.17578/3-3-1), read in memory, references and proofs removed (5,036 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's main strategy trades a one-day-ahead forecast from the current close, and our data cannot both trade at that close and supply its 2500-session estimation window with at least three years left to test. The authors' simpler comparison rules are listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.1658, annual vol: None
- Where: Table 7, model column, annualised return including transaction costs and net interest: USDDEM (extended model) 16.58%, the figure given here; USDJPY (basic model) 25.32%. The paper reports no Sharpe ratio, volatility or combined portfolio.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry codes the Stochastics 70/30 comparison rule, not the authors' main strategy. Theirs goes long the dollar when the cointegration model's one-day-ahead Close forecast exceeds today's Close, short when below (USDMII for mark, USJYI for yen). It is estimable from futures high, low and settlement prices. (the paper: "our model yields by far the highest annualized return rates")

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hlc-cointegration-fiess-1999 --match yes` (or `--match no --note "..."`)
