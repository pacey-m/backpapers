# Hurst-Filtered Bollinger Mean Reversion of Stocks Hedged Against the S&P 500 (HBB) (`hbb-hurst-spread-balemarthy-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Hurst-Filtered Mean Reversion in Stock-Index Spreads: The HBB Model (Pragnyatejas Balemarthy, 2026). https://doi.org/10.5281/zenodo.24166559
- Found by: openalex (`doi:10.5281/zenodo.24166559`); text used: full text (https://zenodo.org/records/24168096/files/HBB_Model_Working_Paper_v2.pdf), read in memory, references and proofs removed (809 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a complete trading rule in its text and Pine Script code, using only 15-minute prices of US stocks and the S&P 500, which the intraday engine can supply with SPY as the index.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 1); our own choice: Exact decision times and the fill convention follow the engine.
- Rule 2: found in the paper (Section 8, p. 5); our own choice: Which ten stocks are traded, and SPY for the index.
- Rule 3: found in the paper (Section 2.1, p. 2)
- Rule 4: found in the paper (Section 2.2, p. 2)
- Rule 5: found in the paper (Section 2.3, p. 2)
- Rule 6: found in the paper (Section 2.4, p. 2)
- Rule 7: found in the paper (Section 2.5, p. 3)
- Rule 8: found in the paper (Section 2.6, p. 3)
- Rule 9: found in the paper (Section 3, exit table, p. 3)
- Rule 10: found in the paper (Section 3, exit table, p. 3)
- Rule 11: found in the paper (Section 3, exit table, p. 3)
- Rule 12: found in the paper (Section 3, exit table, p. 3)
- Rule 13: found in the paper (Section 2.6, p. 3); our own choice: Gross exposure of 10% of NAV per trade and netting of the SPY hedges.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade only AAPL and NVDA, the two chart anecdotes. The paper says a first systematic test needs at least 10 large US stocks. Run the same per-stock model on at least 10 large US stocks, chosen without hindsight (e.g. largest S&P 500 members at the test's start), each hedged with SPY. (the paper: "A first systematic test needs fifteen-minute data for at least 10 large US stocks")

## Notes from extraction to coding
Compute per stock on the 15-minute bar closes of the stock and SPY, aligned on common timestamps. Full warm-up is about 800 bars (520 for the regression plus 261 spread values for the AR(1) fit), so request enough history; do nothing for a stock until all its quantities exist. b_s and a_s for bar s come from the rolling fit shifted by one bar. In the Hurst moments each term uses its own bar's b_s, as Pine's sma of a series does. In the AR(1) fit use 260 pairs (spread_{s-1}, spread_s - spread_{s-1}) ending at the current bar. A crossover needs the previous bar's z, including across the overnight gap. Trade state (direction, entry bar, entry half-life, entry b) must be recoverable deterministically. One way is to replay the state machine, starting flat, over a long stretch of the available bar history (at least several hundred bars after warm-up) and emit weights only when the replayed state differs from the current holdings. Count bars held in actual bars, so early-close days have fewer. When one stock's trade changes, pass the other open trades' entry weights unchanged. META traded as FB until June 2022, and BRK-B may be written BRK.B by the intraday data source; check both have history from 2016. Stock splits (for example AAPL 2020, AMZN and GOOGL 2022) must not appear as price jumps in the bars.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hbb-hurst-spread-balemarthy-2026 --match yes` (or `--match no --note "..."`)
