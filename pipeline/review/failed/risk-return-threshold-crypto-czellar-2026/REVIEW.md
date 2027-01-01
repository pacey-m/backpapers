# Dynamic Sharpe Ratio Switching on Five-Minute Crypto (Multifractal Volatility) (`risk-return-threshold-crypto-czellar-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: Multifractal Cryptocurrencies (Veronika Czellar, Engin Iyidogan, 2026). https://doi.org/10.1080/07350015.2026.2776107
- Found by: openalex (`doi:10.1080/07350015.2026.2776107`); text used: full text (https://tandf.figshare.com/articles/dataset/Multifractal_Cryptocurrencies/35349789/1/files/72665064.pdf), read in memory, references and proofs removed (591 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only five-minute crypto prices, and the appendix gives the fitted model parameters, so it can be run on BTC, ETH and LTC. The main text defining the threshold rule was not available, so the ratio, the threshold and the mean equation are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Supplementary Appendix A); our own choice: The restriction to BTC, ETH and LTC is forced by our data.
- Rule 2: found in the paper (Appendix E, Table E.1, 5 min rows)
- Rule 3: found in the paper (Appendix C); our own choice: The exact mean equation and the definition of the daily momentum term.
- Rule 4: found in the paper (Appendix B); our own choice: The binomial two-value components and the transition probability formula.
- Rule 5: found in the paper (Appendix F); our own choice: 2,000 particles and the fixed random seed.
- Rule 6: our own choice: The whole definition of the ratio as one-step forecast mean over forecast volatility; the abstract only says the signals are threshold-based on the risk-return trade-off.
- Rule 7: found in the paper (Table I.1 note); our own choice: The whole threshold formula; the paper's threshold is in the main text, which was not available.
- Rule 8: found in the paper (Appendix M); our own choice: Being in cash before the first signal; holding between signals is inferred from the return formulas.
- Rule 9: found in the paper (Appendix K); our own choice: Three sleeves of one third instead of five of one fifth.
- Rule 10: found in the paper (Appendix M, equation M.3); our own choice: The floor at zero for a short sleeve.
- Rule 11: found in the paper (Appendix K); our own choice: Expressing the sleeves as target weights of total NAV and the cap of 2 on absolute weights.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules reset every coin to ±1/3 of NAV whenever any coin switches. Appendix K gives equal initial capital only; each coin's sleeve then compounds without rebalancing. Target weights should be each sleeve's current signed position value over total NAV, so non-switching coins are not traded. (the paper: "after date T , the five cryptocurrency-specific capital paths are aggregated without rebalancing")

## Notes from extraction to coding
Use 5-minute bars, with decision times every 5 minutes; the last one of the day is "close".

Keep between calls: the particle arrays, the time of the last processed bar, and for each coin its position (-1, 0, +1), V and P0. On each call, process all unprocessed bars in time order.

Start each filter on the earliest history available. The first return that can be filtered is the one with 288 earlier returns. Run at least a few days of bars before trusting signals. Warm-up bars only update the filter; they do not open positions or move sleeve values.

Seed one numpy Generator per coin once (for example 12345, 12346, 12347), so that runs are repeatable.

Store the particles as an N x kbar boolean array (True = m0). Component k=1 is the slowest and k=kbar has switching probability gbar. A redraw may give the same value as before.

Compute weights in logs and subtract the maximum before exponentiating. Systematic or multinomial resampling are both fine.

If a bar is missing, skip it: do not create a zero return. Compute the next return from the last available close.

At the decision time, r_(t-1) in the forecast is the return of the bar that has just closed, and D is the mean of the latest 288 returns including it.

Sleeves: start with V = 1/3 and position 0. When several coins switch at the same decision, first value every sleeve at the current closes, then reset V and P0 for the switching ones only, then compute NAV and all weights. For a switching coin the weight is then plus or minus V/NAV. A short sleeve whose value reaches zero stays at zero, with weight 0, from then on. The 2x cap only scales the weights sent, not the stored V and P0.

Vectorise the filter across particles and components, because there are about 105,000 bars per coin per year.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review risk-return-threshold-crypto-czellar-2026 --match yes` (or `--match no --note "..."`)
