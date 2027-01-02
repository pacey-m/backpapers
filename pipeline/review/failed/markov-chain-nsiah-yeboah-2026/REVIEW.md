# Five-State Markov Chain Long/Flat Timing of the S&P 500 (`markov-chain-nsiah-yeboah-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Discrete-State Markov Chains for Directional Return Forecasting: A Regime-Dependent Re-Examination of Nordea Bank AB and the S&P 500 (Isaac Nsiah Yeboah, 2026). https://doi.org/10.4236/jfrm.2026.154030
- Found by: openalex (`doi:10.4236/jfrm.2026.154030`); text used: full text (https://content.scirp.org/pdf/jfrm_2411186.pdf), read in memory, references and proofs removed (7,244 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a daily long/flat rule driven by a five-state Markov chain on returns, applied to the S&P 500 and to Nordea. The S&P 500 version can be built in full with SPY; Nordea is a Swedish stock that our data do not cover.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.637, annual return: 0.088, annual vol: 0.1383
- Where: Table 10, p. 606: S&P 500 Markov signal, net of 5 bps per position change, test window 2023-07-07 to 2026-09-28, price returns, zero risk-free rate (gross Sharpe 0.919; buy-and-hold 1.202).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data, p. 591); our own choice: SPY in place of the index, and all NYSE sessions rather than the dates common to both markets
- Rule 2: found in the paper (Section 3.7, Economic Evaluation, p. 597); our own choice: deciding one minute before the close and filling at the close
- Rule 3: found in the paper (Section 3.5, Out-of-Sample Forecasting Design, p. 595); our own choice: counting the 21-session blocks on NYSE sessions
- Rule 4: found in the paper (Section 3.2, State-Space Construction, p. 594); our own choice: linear quantile interpolation
- Rule 5: found in the paper (Section 3.3, Maximum-Likelihood Estimation, p. 594)
- Rule 6: found in the paper (Section 3.5, p. 596)
- Rule 7: found in the paper (Section 3.7, Economic Evaluation, p. 597)

## Notes from extraction to coding
Decision time is 'close-1'. The history at a decision is the regular-session closes of earlier days plus today's price at the decision time. Make the computation stateless: let a be the index of the 2023-07-06 return and t the index of today's return; if t < a, hold nothing; otherwise the estimation end is e = a + 21*floor((t - a)/21), and boundaries, transition counts and state means use returns from 2016-01-05 through e only. When e is today, today's return comes from the close-1 price. The backtest should start at 2023-07-06, not sit in cash from 2018, so set the required history or warm-up accordingly (about 1,890 NYSE returns from 2016-01-05). Count only transitions with both days inside the window. If a state's row has no observations (practically impossible), hold cash. Use np.quantile with its default linear method. The weight is either 1.0 or 0.0, and no trade is needed when it does not change.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review markov-chain-nsiah-yeboah-2026 --match yes` (or `--match no --note "..."`)
