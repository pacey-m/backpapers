# Double Linear Long-Short Policy on Bitcoin (`double-linear-btc-hsieh-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: On Robustness of Double Linear Trading with Transaction Costs (Chung-Han Hsieh, 2022). https://arxiv.org/abs/2209.12383
- Found by: arxiv (`arxiv:2209.12383`); text used: full text (https://arxiv.org/html/2209.12383), read in memory, references and proofs removed (4,256 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a complete long-short trading policy (the double linear policy) and backtests it on Bitcoin, its own market. It needs only daily BTC-USD closes, which we have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section IV-B, Backtesting with Cryptocurrency)
- Rule 2: found in the paper (Section IV-B (backtest period); Remark 2.3(i) for the equal split); our own choice: Allocation constant 0.5 for the backtest
- Rule 3: found in the paper (Section II-C, Account Value Dynamics, Equation (2))
- Rule 4: found in the paper (Section IV-B (weight 1/4) and Section II-B, Equation (1))

## What a second reading of the paper found
Sent back for correction before the code was written.

- Both books start at the close of 2017-12-31, labelled "our choice", but the paper starts its Bitcoin backtest on 2 January 2020. The data cover that date, and positions depend on the path since the start. Initialise L = S = 0.5 at the 2020-01-02 close and begin trading there. (the paper: "within the period from January 02, 2020 to August 01, 2022")

## Notes from extraction to coding
Recompute L and S from scratch on each call: take BTC-USD closes from 2020-01-02 (inclusive) to the decision date, compute simple returns, then take the cumulative product of the two factors. The first return used is that of 2020-01-03. Before 2020-01-02, and on that date, the weight is 0. Request the full history (expanding window), not a rolling one, so the 2020-01-02 anchor stays in the data. Skip missing prices by computing returns between consecutive available closes. Return the new target every day, not 'no change'. Only the ratio of L to S matters, so the initial scale is arbitrary.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review double-linear-btc-hsieh-2022 --match yes` (or `--match no --note "..."`)
