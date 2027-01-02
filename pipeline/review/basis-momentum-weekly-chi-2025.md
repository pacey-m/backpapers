# Weekly Commodity Futures Basis-Momentum Spread (`basis-momentum-weekly-chi-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: News Sentiment and Commodity Futures Investing (Yeguang Chi, Lina El-Jahel, Thanh Vu, 2026). https://doi.org/10.2139/ssrn.7827262
- Found by: ssrn (`doi:10.2139/ssrn.7827262#commodity-futures-basis-momentum-long-short-weekly`); text used: full text (https://openrepository.aut.ac.nz/server/api/core/bitstreams/90d2efd6-4b85-4c20-bdfe-4eca92cc321c/content), read in memory, references and proofs removed (4,526 characters)
- One of several strategies in this paper: Commodity futures basis-momentum long-short (weekly): Each week, sort commodity futures into quartiles on basis-momentum (past performance of the first nearby contract minus that of the second, following Boons and Prado), go long the top quartile and short the bottom, trade at the next Monday's close and hold for one week (Table 3). The paper states no formula or lookback of its own.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports a weekly long-short quartile portfolio on basis-momentum, and the signal can be computed from front and second-contract futures returns for 20 of its 24 commodities. The signal differs from the basis and skewness entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.535, annual return: 0.09175, annual vol: None
- Where: Table 3, basis-momentum row, Q4-Q1 after transaction costs: 24 commodity futures, weekly, one-day lag, sample from 1998 to 2021.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Commodity Futures Data); our own choice: Restricted to the 20 markets available to us, with CME look-alikes for the softs.
- Rule 2: found in the paper (Section 2.1.1, Returns of Commodity Futures)
- Rule 3: found in the paper (Section 1, Introduction); our own choice: The formula and the 52-week lookback are not stated in the paper.
- Rule 4: our own choice: The data-completeness filter and the minimum of 8 markets.
- Rule 5: found in the paper (Table 3, note); our own choice: Group size is floor(n/4).
- Rule 6: found in the paper (Table 3, note); our own choice: Equal weights within each group and 100% notional per side.
- Rule 7: found in the paper (Section 3.1)

## Notes from extraction to coding
Resample each series to weeks ending Friday and take the last available close, so a holiday Friday uses the prior session. The current week's close is the decision-date close. Do not forward-fill a week with no data for a contract: that market lacks a complete 52-week window and is excluded (53 week-end closes are needed). The thinly traded look-alikes (KT, YO, CJ, TT) may have gaps, especially in the second contract. Use returns or ratios only, never price levels. Break ties deterministically by ticker order. Return weights only for the front contracts, with every `2=F` ticker at 0. Recompute weights every week and do not carry over the prior week's weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review basis-momentum-weekly-chi-2025 --match yes` (or `--match no --note "..."`)
