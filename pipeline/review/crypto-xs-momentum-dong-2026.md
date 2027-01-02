# Crypto Cross-Sectional Momentum with 7, 14 and 28-Day Return Ranks (`crypto-xs-momentum-dong-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Carry and Momentum in Cryptocurrency Perpetual Futures: Funding Crowding, Structural Regimes, and Multi-Factor Portfolio Construction (2020–2026) (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25529039
- Found by: openalex (`doi:10.5281/zenodo.25529039#crypto-cross-sectional-momentum-7-14-28-day-ranks`); text used: full text (https://zenodo.org/records/25529040/files/Dong_2026_Carry_and_Momentum_Crypto_Perpetuals.pdf), read in memory, references and proofs removed (1,861 characters)
- One of several strategies in this paper: Crypto cross-sectional momentum (7/14/28-day ranks): The paper's standalone momentum sleeve, testable from prices alone: each day rank liquid crypto pairs by the average of their 7-, 14- and 28-day return ranks, go long the top quarter and short the bottom quarter (50% each), and average seven overlapping daily tranches. Uses a fixed list of Yahoo -USD pairs instead of the point-in-time top 30 perpetuals by volume, so it carries survivorship bias.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a standalone cross-sectional momentum portfolio whose signal needs only daily prices and volume. It differs from the main entry because it uses no funding data, and it is built here on Yahoo spot crypto pairs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.24, annual return: 0.3474, annual vol: 0.27
- Where: Table 2, Panel B, Standalone Momentum (MOM): Top-30 point-in-time quartile, February 2020 to November 2026, net of 5 bps one-way costs and including funding. The annual return is the CAGR.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Strictly Causal Eligibility, p. 4)
- Rule 2: found in the paper (Section 2.2, Strictly Causal Eligibility, p. 4); our own choice: Requiring closing prices 7, 14 and 28 days back.
- Rule 3: found in the paper (Section 2.2, Strictly Causal Eligibility, p. 4); our own choice: The mean is taken over active days only.
- Rule 4: found in the paper (Section 3, equations (1)-(2), p. 5)
- Rule 5: found in the paper (Algorithm 1, step 3, p. 6)
- Rule 6: found in the paper (Section 3, p. 5); our own choice: Fractional slot at the boundary when N/4 is not a whole number.
- Rule 7: found in the paper (Section 3, p. 5)
- Rule 8: found in the paper (Section 2.2, Drift-Adjusted Turnover & Equal Gross Exposure, p. 5); our own choice: Dropping inactive coins before scaling each side separately.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The fixed list drops FTM, FTT, LUNA, SRM and TOMO, which the paper deliberately includes, and later listings such as SOL, DOT and AVAX that a point-in-time volume screen would pick up. Add every such coin with usable Yahoo history; each enters when eligible and leaves when trading stops. (the paper: "BTSUSDT, CVCUSDT, FTMUSDT, FTTUSDT, LUNAUSDT, MKRUSDT")

## Notes from extraction to coding
Yahoo's volume for -USD crypto pairs is already in US dollars, so do not multiply it by the price. The strategy can be stateless: on each decision day rebuild the seven tranche portfolios from the history window (at least 36 calendar days). Treat a missing or non-positive close or volume as inactive. Lags are calendar days (rows of the crypto calendar), and a missing price at d-k makes the coin ineligible. For the fractional quartile, sort scores descending and treat each tie group as occupying positions [a, a+m). Its total slot share is the overlap of that interval with [0, Q), split equally among its m members, and each member's weight is 0.5*share/Q. Do the same ascending for the short side. If fewer than 4 coins are eligible on a tranche day, that tranche is empty. Average over the non-empty tranches before the final rescaling. If either side is empty after netting, hold cash. Some series (for example EOS, MKR, OMG, WAVES) may go stale or stop after rebrands or delistings, and the activity filter handles this.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-xs-momentum-dong-2026 --match yes` (or `--match no --note "..."`)
