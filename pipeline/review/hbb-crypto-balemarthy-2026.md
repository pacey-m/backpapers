# HBB Stock-Index Rule Transferred to Crypto by the Library: ETH and LTC Hedged Against Bitcoin (`hbb-crypto-balemarthy-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Hurst-Filtered Mean Reversion in Stock-Index Spreads: The HBB Model (Pragnyatejas Balemarthy, 2026). https://doi.org/10.5281/zenodo.24166559
- Found by: openalex (`doi:10.5281/zenodo.24166559#hbb-on-crypto-spreads-against-bitcoin`); text used: full text (https://zenodo.org/records/24168096/files/HBB_Model_Working_Paper_v2.pdf), read in memory, references and proofs removed (809 characters)
- One of several strategies in this paper: HBB on crypto spreads against Bitcoin: The same Hurst- and half-life-filtered z-score entries and exits on 15-minute bars, applied to ETH-USD and LTC-USD, each hedged with BTC-USD.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no crypto strategy: it defines HBB only for US stocks hedged with the S&P 500. This entry is the library's own transfer of that rule, with signal, windows, entries and exits unchanged, to ETH and LTC hedged with BTC.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, The model); our own choice: The whole crypto application is the library's transfer: ETH and LTC against BTC, the 24/7 calendar and a decision at every bar. The paper covers only US stocks against the S&P 500.
- Rule 2: found in the paper (Section 2.1, Hedge ratio and spread); our own choice: Coin and BTC in place of the paper's stock and S&P 500.
- Rule 3: found in the paper (Section 2.1, Hedge ratio and spread)
- Rule 4: found in the paper (Section 2.2, Z-score); our own choice: Population standard deviation, as the Pine Script default.
- Rule 5: found in the paper (Section 2.3, Hurst estimate)
- Rule 6: found in the paper (Section 2.4, Hurst cutoff)
- Rule 7: found in the paper (Section 2.5, Half-life filter)
- Rule 8: found in the paper (Section 2.6, Entry rule)
- Rule 9: found in the paper (Section 3, Exit rules table)
- Rule 10: found in the paper (Section 3, Exit rules table); our own choice: Rounding up, as in the Pine Script.
- Rule 11: found in the paper (Section 3, Exit rules table)
- Rule 12: found in the paper (Section 3, Exit rules table)
- Rule 13: found in the paper (Section 2.6, Entry rule); our own choice: Coin and BTC in place of stock and index, the 0.5 coin-leg weight per spread, netting of BTC legs, the gross cap of 2 and trading only when a position changes.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry is labelled a side strategy, "HBB on crypto spreads against Bitcoin", but the paper has no crypto, Bitcoin, ETH or LTC strategy. It defines and proposes to test only US stocks hedged with the S&P 500. The crypto version should not be entered as the paper's strategy; drop it, or label it clearly as the library's own transfer.

## Notes from extraction to coding
Follow the paper's Pine Script logic.

Series: beta and alpha are rolling OLS values on 520 bars, lagged by one bar. The spread, the Hurst squared changes (using b(i) inside each squared term) and the half-life regression are all rolling series built from those lagged fits. At least about 800 bars (roughly 9 days) of 15-minute history are needed before the first signal; stay flat until then. Load more history than that for the state replay.

Bar order: for an open trade, check the exits first. If it exits, do not enter on that bar. Entries require the crossover condition on the current bar only.

Bars held = current bar index minus entry bar index. The time limit is min(130, ceil(3 * entry half-life)).

State: each spread needs its direction, entry bar, entry b and entry half-life. Either keep these in the strategy object, or reconstruct them deterministically by replaying the state machine from flat over a long trailing window (for example 2,000 bars or more; trades last at most 130 bars).

Missing bars: align the three series on common timestamps and do not trade a spread whose current bar is missing. If a variance or m_L is zero or not finite, treat the filters as failed for entries.

Weights: a negative fitted b is used as is, so both legs then have the same sign.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hbb-crypto-balemarthy-2026 --match yes` (or `--match no --note "..."`)
