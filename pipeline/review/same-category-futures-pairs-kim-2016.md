# Same-Category Futures Cointegration Pairs Trading (`same-category-futures-pairs-kim-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Study on Pairs Trading Performance in Global Futures Markets (Beomsu Kim, Heung Sik Choi, Sunwoong Kim, 2016). https://doi.org/10.7737/kmsr.2016.33.4.001
- Found by: openalex (`doi:10.7737/kmsr.2016.33.4.001#same-category-futures-pairs`); text used: full text (https://koreascience.or.kr/article/JAKO201609636668755.pdf), read in memory
- One of several strategies in this paper: Same-category futures pairs: The same yearly cointegration selection, EMA-turn entries, exits and fixed-fraction sizing, applied only to up to five pairs whose two futures belong to the same category (for example two grains or two energy contracts), checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and test the same-category pairs portfolio in full and report its result separately, and it can be built from daily futures settlements. It trades different pairs from the cross-category entry, so it is a distinct set of positions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, p. 5); our own choice: The subset of markets available to us and leaving out mini duplicates.
- Rule 2: found in the paper (Section 4.3, p. 8); our own choice: The 100-price minimum is applied to each formation year, as the paper applies it for yearly tests.
- Rule 3: found in the paper (Section 6, p. 13); our own choice: Rebased return indexes instead of quoted prices; order of the legs; discarding non-positive hedge ratios.
- Rule 4: found in the paper (Section 4.3, p. 8); our own choice: Maximum lag of 12 and the standard Dickey-Fuller 1% critical value.
- Rule 5: found in the paper (Section 4.3, p. 8); our own choice: Definition of the run as same-sign days and the tie-break.
- Rule 6: found in the paper (Section 5.1, p. 10); our own choice: Smoothing constant 2/11 and the start date of the average.
- Rule 7: NOT found in the paper
- Rule 8: found in the paper (Section 5.1, p. 10)
- Rule 9: found in the paper (Section 5.1, p. 10); our own choice: Sigma fixed at its value on the entry day.
- Rule 10: NOT found in the paper
- Rule 11: found in the paper (Section 5.2, p. 10); our own choice: Converting the 4% risk into weights using a one-sigma stop distance and continuous positions.
- Rule 12: our own choice: Netting by market, the gross cap of 2 and holding unchanged between trades.
- Rule 13: NOT found in the paper

## Notes from extraction to coding
The universe has 37 tickers. Request about 800 sessions of history so that both formation years and the year-to-date are available. A simple stateless design works best: on each decision date, rebuild the current year's pair selection from years Y-2 and Y-1, then replay the daily signals from the first session of Y to the decision date to find the open trades and their stored entry weights. Return 'no change' if the set of open trades (pair and side) equals that of the previous session. On the first session of a year, return the new target (normally all zeros) so that old positions are closed. Do not rely on the engine's entry price, because legs can be shared between pairs and are netted.

Orthogonal regression with y = P1 and x = P2: let v1 = var(P1), v2 = var(P2) and c = cov(P1, P2). Then h = (v1 - v2 + sqrt((v1 - v2)^2 + 4*c^2)) / (2*c) and a = mean(P1) - h*mean(P2). Skip pairs with c <= 0.

For the ADF lag choice, compare all p on the same effective sample (drop the first 12 observations), then use the chosen p. SBC = n*ln(SSR/n) + k*ln(n).

sigma_entry and S_entry are taken on the signal day. The 30-session count starts on the entry signal day, so the exit signal is issued 30 sessions after it. Exits are evaluated before entries on each day. A trade closed by stop or time may reopen the same day only if a fresh entry condition holds in that direction. A missing price on a day means no signal for that pair that day. The 504-session sigma uses the pair's common dates and may use fewer if fewer exist (minimum 200). RTY=F enters the screen only once it meets the 100-prices-per-year requirement.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review same-category-futures-pairs-kim-2016 --match yes` (or `--match no --note "..."`)
