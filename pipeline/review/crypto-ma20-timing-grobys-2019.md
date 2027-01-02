# 20-Day Moving Average Timing on Altcoins (`crypto-ma20-timing-grobys-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical trading rules in the cryptocurrency market (Klaus Grobys, Shaker Ahmed, Niranjan Sapkota, 2020). https://doi.org/10.1016/j.frl.2019.101396
- Found by: openalex (`doi:10.1016/j.frl.2019.101396`); text used: full text (https://osuva.uwasa.fi/server/api/core/bitstreams/6d20e4ef-7741-419e-b2ea-0cb103bfa1dd/content), read in memory, references and proofs removed (2,708 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a long-or-cash moving-average rule on daily cryptocurrency closes, with the 20-day version on its ten coins excluding Bitcoin as the main result. Eight of those ten have enough free daily price history; NXT and MaidSafeCoin do not and are left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.4563, annual vol: None
- Where: Table A3, Panel B, row (1,20), average APR over the 10 coins excluding Bitcoin (also quoted in Section 3); we trade only 8 of them. It is the average of the coins' mean daily log-price payoffs times 365, gross of trading costs, not a compounded portfolio return. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1); our own choice: Dropping NXT and MaidSafeCoin for lack of data.
- Rule 2: found in the paper (Table 1 title; formulas in Section 2.2)
- Rule 3: found in the paper (Section 2.2)
- Rule 4: found in the paper (Section 2.2)
- Rule 5: found in the paper (Note to Table 1); our own choice: Fixed 1/N slices with cash for coins that are off, daily reset, and N counting only coins with data.
- Rule 6: found in the paper (Section 2.1); our own choice: Orders fill at the next day's close.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade BTC, following the 11-coin robustness version. The paper's main result (Data section, abstract's 8.76% p.a.) excludes Bitcoin from the primary sample, and that version is computable. Drop BTC-USD and trade XRP, LTC, ETH, DOGE, PPC, BTS, XLM and NMC, equally weighted at 1/N (normally 8). (the paper: "the cryptocurrency markets for many years, we excluded Bitcoin from the")

## Notes from extraction to coding
Compare log(close_t) with mean(log(close_{t-19..t})), not the price with its arithmetic average. Do not trade or include BTC-USD. A coin counts towards N on a date only if it has a positive, non-missing close on that date and on all of the previous 19 calendar days; otherwise its weight is 0 and it is excluded from N. Do not forward-fill a series that has stopped. If N is 0, hold cash. Return the full target weight vector every day. A tie (log close equal to the mean) means out. Most altcoin series on Yahoo start on 2017-11-09, which is enough history for the first decisions in 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-ma20-timing-grobys-2019 --match yes` (or `--match no --note "..."`)
