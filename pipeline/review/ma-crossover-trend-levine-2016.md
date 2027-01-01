# 12-Month Time-Series Momentum on Futures (Volatility-Sized) (`ma-crossover-trend-levine-2016`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Which Trend Is Your Friend? (Ari Levine, Lasse Heje Pedersen, 2016). https://doi.org/10.2469/faj.v72.n3.3
- Found by: openalex (`doi:10.2469/faj.v72.n3.3`); text used: full text (https://research-api.cbs.dk/ws/files/60084063/lasse_heje_pedersen_et_al_which_trend_is_your_friend_publishersversion.pdf), read in memory, references and proofs removed (3,498 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests volatility-sized long/short trend portfolios on futures and forwards that daily prices can compute in full. Its reference version is 12-month (260-day) time-series momentum, which it uses as the basic example and as the benchmark in its trend signature plots.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.45, annual return: 0.142, annual vol: 0.098
- Where: Table 1, p. 62, row TSMOM(260): excess return over cash, before transaction costs, 58 instruments, January 1985 to April 2015.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Empirical Analysis, Data, p. 61); our own choice: Which of the paper's markets are traded is set by our data: 32 CME futures.
- Rule 2: found in the paper (Methodology, p. 61)
- Rule 3: found in the paper (Methodology, Equation 15, p. 61)
- Rule 4: found in the paper (Methodology, p. 62); our own choice: Annualisation with 260 days.
- Rule 5: found in the paper (Methodology, Equation 17, p. 62)
- Rule 6: found in the paper (Methodology, p. 62); our own choice: Minimum history requirement and the proportional cap at gross exposure 2.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules use 22-day TSMOM, chosen only because it is listed first. The paper treats 12-month (260-day) TSMOM as its reference: its introductory example, the "simple" TSMOM in the signature-plot comparisons, and the best performer in Table 1 (Sharpe 1.45 versus 0.97). Use the 260-session log return, requiring 260 sessions of history. (the paper: "the simple 260-day TSMOM and the 20/260 MACROSS strategies")

## Notes from extraction to coding
Use daily simple returns from the back-adjusted series (pct_change). The signal is the sign of the sum of log1p of the last 260 returns, so it needs 261 closes with all 260 returns present; handle NaNs per market. Do not use price differences or levels.

Volatility: returns.ewm(com=60, min_periods=60).std() * sqrt(260), taking the last value. A zero or NaN volatility gives weight 0.

Apply the gross cap of 2 only after all weights are computed. Return a full set of target weights on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-crossover-trend-levine-2016 --match yes` (or `--match no --note "..."`)
