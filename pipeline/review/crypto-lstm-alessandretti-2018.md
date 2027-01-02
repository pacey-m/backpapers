# LSTM Forecasts of Altcoin Returns Measured in Bitcoin (`crypto-lstm-alessandretti-2018`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Anticipating cryptocurrency prices using machine learning (Laura Alessandretti, Abeer ElBahrawy, Luca Maria Aiello, Andrea Baronchelli, 2018). https://arxiv.org/abs/1805.08550
- Found by: arxiv (`arxiv:1805.08550`); text used: full text (https://arxiv.org/html/1805.08550), read in memory, references and proofs removed (11,340 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main result is its LSTM portfolio, which needs only each coin's past daily returns, and a one-neuron network can be rebuilt in numpy. Its training details are largely unstated and our coin list is far smaller, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Results, opening paragraph); our own choice: The list of Yahoo coins
- Rule 2: found in the paper (Results, opening paragraph); our own choice: Treating coins priced on 2017-11-09 as old enough
- Rule 3: found in the paper (Materials and Methods, Forecasting algorithms, Method 3)
- Rule 4: found in the paper (Results, Parameter setting, Method 3); our own choice: Cell form, output layer, scaling, loss, optimiser and initial weights
- Rule 5: found in the paper (Materials and Methods, Forecasting algorithms, Method 3); our own choice: Monthly refit, 365-pair training sample and 30-pair minimum
- Rule 6: found in the paper (Materials and Methods, Evaluation); our own choice: Splitting among fewer than n coins when not enough have a positive forecast
- Rule 7: found in the paper (Results, Parameter setting, Method 3); our own choice: Tie-breaks, record start date and minimum of 10 returns
- Rule 8: found in the paper (Results, opening paragraph); our own choice: Expressing Bitcoin-denominated returns as a short BTC-USD position
- Rule 9: found in the paper (Materials and Methods, Evaluation); our own choice: Resetting to exact target weights every day

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade the SMA benchmark. The paper's best result is Method 3, which needs only prices. Use one LSTM per coin: input its last 50 daily Bitcoin-price returns, 1 neuron, 1000 epochs, predict the next return. Buy the top n positive forecasts equally, choosing n by past Sharpe ratio. Record unstated training details as our choices. (the paper: "long short-term memory recurrent neural networks systematically yields the best return")

## Notes from extraction to coding
Write the LSTM and its backpropagation through time in numpy. Train all coins of one month together as arrays of shape (coins, samples, 50), with a separate set of parameters per coin and a mask for coins with fewer than 365 samples. The loss is the mean over each coin's own samples, so a coin's fit does not depend on which other coins are in the batch. Draw the initial weights once from np.random.RandomState(0) (uniform Glorot-style range) and reuse the same values for every coin and month. Cache fitted parameters by calendar month and daily forecasts by date, so that each model is trained only once. The result must be identical to a fresh recomputation on data truncated at day t. A training pair needs all 51 returns to be present; do not forward-fill long gaps. A model for month M may use only targets dated before the first day of M. Forecasts in the record must come from the model in force on that date, never from a later one. Yahoo crypto volume is already in USD, so do not multiply it by price. In the record, a selected coin with no price on the following day is left out of that day's average (our choice). A record return dated s uses weights formed on s-1 and prices on s, so on day t only returns dated up to t may be used. An n whose record has zero standard deviation is skipped; if every n is skipped, hold nothing. The best n is traded even if its Sharpe ratio is negative. Keep the sum of absolute weights at or below 2 despite floating-point rounding. Drop any ticker without data from the candidates.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 2100 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-lstm-alessandretti-2018 --match yes` (or `--match no --note "..."`)
