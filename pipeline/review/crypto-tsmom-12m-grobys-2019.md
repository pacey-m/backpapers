# Cryptocurrency 12-Month Time-Series Momentum (Long or Short Each Coin) (`crypto-tsmom-12m-grobys-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cryptocurrencies and momentum (Klaus Grobys, Niranjan Sapkota, 2019). https://doi.org/10.1016/j.econlet.2019.03.028
- Found by: openalex (`doi:10.1016/j.econlet.2019.03.028#cryptocurrency-time-series-momentum-12-months`); text used: full text (https://osuva.uwasa.fi/server/api/core/bitstreams/ffee5cb1-92a8-443e-a117-cbaacd8a1028/content), read in memory, references and proofs removed (2,073 characters)
- One of several strategies in this paper: Cryptocurrency time-series momentum (12 months): For each coin separately, go long if its past K-month return is positive and short otherwise, holding one month and rebalancing monthly on the same coin universe. The paper tests K = 12, 6 and 1, with 12 defined first.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a time-series momentum rule on cryptocurrencies that needs only daily closes. It differs from the winner-minus-loser entry because each coin is judged against its own past return, so the book can be net long or net short.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Methodology, p. 7-8); our own choice: Which of the paper's named coins are included, limited by free data coverage
- Rule 2: found in the paper (Section 2, time series momentum definition, p. 8); our own choice: Month-end daily closes; leaving out coins without a price at either date
- Rule 3: found in the paper (Section 2, time series momentum definition, p. 8); our own choice: Treating an exactly zero return as short follows the 'otherwise' wording
- Rule 4: found in the paper (Section 2, p. 8); our own choice: Equal weights and 100% gross exposure
- Rule 5: found in the paper (Section 2, time series momentum definition, p. 8)

## Notes from extraction to coding
Rebalance M on the crypto calendar (last UTC day of the month). Take the month-end close as the last available close on or before the calendar month-end. Require an actual price at both the current month-end and the one 12 months earlier, and do not forward-fill a coin whose data has ended beyond a few days (treat it as ineligible). N counts only eligible coins. Make no decision (stay in cash) until at least one coin has a full 12-month history; the engine's late start for young tickers applies. Check that each Yahoo symbol is the intended coin (Peercoin, Namecoin, Bytecoin, Feathercoin, Reddcoin, Primecoin, Vertcoin) and has usable history from 2023-01-02 or earlier; if one does not, drop it and record that in the deviations. Do not winsorise or trim returns: the paper's trimming was only an ex-post robustness check on payoffs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-tsmom-12m-grobys-2019 --match yes` (or `--match no --note "..."`)
