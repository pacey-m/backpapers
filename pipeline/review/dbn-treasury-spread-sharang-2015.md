# Deep Belief Network Forecast of the 5-Year vs 10-Year Treasury Futures Spread (`dbn-treasury-spread-sharang-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Using machine learning for medium frequency derivative portfolio trading (Abhijit Sharang, Chetan Rao, 2015). https://arxiv.org/abs/1512.06228
- Found by: arxiv (`arxiv:1512.06228`); text used: full text (https://arxiv.org/pdf/1512.06228), read in memory, references and proofs removed (2,090 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a trading rule on 5-year and 10-year Treasury note futures, and both markets are in the engine with daily open and close. The deep belief network and classifier can be rebuilt deterministically in numpy, although our training history is much shorter than the authors'.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section II, Dataset and raw features)
- Rule 2: found in the paper (Section II, raw features); our own choice: Moving averages include the current session; the trend is a ratio rather than a difference.
- Rule 3: found in the paper (Section II, raw features); our own choice: Minimum and maximum are taken from the training sample only.
- Rule 4: found in the paper (Section IV.A, Portfolio weights); our own choice: Returns are used in place of price levels, with the ZN to ZF price ratio fixed at 1.07.
- Rule 5: found in the paper (Section II, data split); our own choice: Expanding window refitted each January.
- Rule 6: found in the paper (Section IV.B.1, DBN training); our own choice: Binarisation by a 0.5 probability threshold.
- Rule 7: found in the paper (Section IV.B.1, DBN training); our own choice: One contrastive divergence step, learning rate 0.01 and a fixed seed.
- Rule 8: found in the paper (Section IV.B.2, Supervised learning); our own choice: Choice of logistic regression among three classifiers, penalty 0.01, learning rate 0.1 and a cap of 1000 epochs.
- Rule 9: found in the paper (Section IV.D, Trading strategy); our own choice: Direction reversed relative to the sentence: long when a rise is forecast.
- Rule 10: found in the paper (Section IV.D, Trading strategy); our own choice: ZN to ZF price ratio fixed at 1.07 to turn contracts into money weights; full position scaled to 1.0 of NAV in ZF.
- Rule 11: found in the paper (Section IV.D, Trading strategy); our own choice: Each overlapping tranche is sized at one fifth of the full position.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules set ZF and ZN NAV weights at 1.0 and -0.8, treating the paper's ratio of contracts as a ratio of money. Both contracts have $100,000 face value but different prices. To hold 10 ZF against 8 ZN, the ZN weight should be -0.8 × (ZN price / ZF price) times the ZF weight, with opposite sign. (the paper: "is 10 units of ZF and 8 units of ZN")

## Notes from extraction to coding
Use only numpy, pandas and math. Prices are back-adjusted, so use only ratios and returns within each series. Do not compute the ZN/ZF price ratio from the data; use the constant 1.07 in both the label and the weights. If an open is missing or non-positive, use the close as the day's price.

Fitting: for decision year Y, use only rows dated before 1 January Y whose label end (t+5) is also before that date. Require at least 500 usable rows; otherwise that day's forecast is unavailable. Cache the fitted model by year. Seed a local np.random.RandomState (for example 0) afresh for each yearly fit, so results do not depend on call order.

Scaling: fit min and max on the training part only, apply the same to validation and later days, and do not clip. Guard against a zero range.

RBM: initialise weights from N(0, 0.01), biases at 0. Use CD-1 with mini-batch mean gradients. The Gaussian visible units have unit variance, so the reconstruction is the linear mean a + W h. The Bernoulli visible units of the second machine use sigmoid reconstructions. Sample binary hidden states in the positive phase and use probabilities in the negative phase. Train the second machine on the first machine's hidden probabilities. For the final code, pass probabilities through layer 1 and threshold only the layer 2 output at 0.5.

Logistic regression: start from zero weights and use full-batch gradient ascent on the mean log-likelihood minus 0.01/2 times ||w||^2, with no penalty on the intercept. After each epoch, record validation accuracy and keep the weights of the earliest epoch with the highest value.

Tranches: s is the mean of the forecasts for days t-4 to t, each made with the model in force for that day's calendar year. A forecast that is unavailable counts as 0. Weights are ZF=F = s and ZN=F = -0.856*s, so gross exposure is at most 1.856.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dbn-treasury-spread-sharang-2015 --match yes` (or `--match no --note "..."`)
