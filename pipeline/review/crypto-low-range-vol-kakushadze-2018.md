# Calm Minus Wild Coins: Low Intraday-Range Volatility in Crypto (`crypto-low-range-vol-kakushadze-2018`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cryptoasset Factor Models (Zura Kakushadze, 2018). https://arxiv.org/abs/1811.07860
- Found by: arxiv (`arxiv:1811.07860#crypto-low-intraday-volatility`); text used: full text (https://arxiv.org/html/1811.07860), read in memory, references and proofs removed (9,691 characters)
- One of several strategies in this paper: Crypto low intraday volatility: The paper finds a negative cross-sectional coefficient on the log of the average squared high-low range over close for the previous 20 days. Each day, buy the calmer coins and short the more volatile ones across a broad set of crypto pairs.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper measures a negative cross-sectional relation between 20-day high-low volatility and the next day's crypto return but forms no portfolio, so it is built as a plain long-short trade on that pattern. It uses a slow volatility signal, distinct from the one-day reversal entry, and needs only daily high, low, close and volume.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Footnote 3, Section 1); our own choice: The fixed list of Yahoo pairs, with USDT-USD as the only stablecoin.
- Rule 2: found in the paper (Section 2.3, Estimation Period and Universe); our own choice: Checking the filter over the 20-day window on each date; the market cap requirement is dropped.
- Rule 3: found in the paper (Section 2.2.4, Intraday Volatility, equations 13-14)
- Rule 4: found in the paper (Section 1, Introduction; direction from the t-statistics of hlv in Tables 1-12); our own choice: The paper forms no portfolio: the median split, equal weights, 50/50 sizing, middle coin and 4-coin minimum are ours.
- Rule 5: found in the paper (Section 1, Introduction); our own choice: Daily resetting of weights and execution at the next day's close.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules leave stablecoins out (our choice). The paper's universe (footnote 3; Section 2.3) takes every digital asset passing the data filters, with no stablecoin exclusion. Add stablecoins with Yahoo data, such as USDT-USD, under the same eligibility test; they would normally fall in the long half. (the paper: "all digital assets that have data on https://coinmarketcap.com a priori are included")

## Notes from extraction to coding
The signal window includes the decision day t (20 daily bars ending at t). Average the squared ratios first, then take 0.5*ln. Drop a coin if any of the 20 bars is missing, has volume <= 0, or if hlv is not finite. USDT-USD is treated exactly like the other pairs, with no special case. With n eligible coins, k = n // 2; long the k lowest hlv at +0.5/k each and short the k highest at -0.5/k each; all other coins get weight 0. Break ties by ticker name so the result is deterministic. Return a full set of target weights every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-low-range-vol-kakushadze-2018 --match yes` (or `--match no --note "..."`)
