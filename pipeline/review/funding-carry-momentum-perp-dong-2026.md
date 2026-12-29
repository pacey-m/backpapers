# Crypto Cross-Sectional Momentum (7/14/28-Day Ranks) (`funding-carry-momentum-perp-dong-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Carry and Momentum in Cryptocurrency Perpetual Futures: Funding Crowding, Structural Regimes, and Multi-Factor Portfolio Construction (2020–2026) (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25529039
- Found by: openalex (`doi:10.5281/zenodo.25529039#crypto-cross-sectional-momentum-7-14-28-day-ranks`); text used: full text (https://zenodo.org/records/25529040/files/Dong_2026_Carry_and_Momentum_Crypto_Perpetuals.pdf), read in memory, references and proofs removed (1,861 characters)
- One of several strategies in this paper: Crypto cross-sectional momentum (7/14/28-day ranks): The paper's standalone momentum sleeve, testable from prices alone: each day rank liquid crypto pairs by the average of their 7-, 14- and 28-day return ranks, go long the top quarter and short the bottom quarter (50% each), and average seven overlapping daily tranches. Uses a fixed list of Yahoo -USD pairs instead of the point-in-time top 30 perpetuals by volume, so it carries survivorship bias.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its standalone momentum sleeve in full, and its signal needs only daily prices. It can be tested on crypto pairs, with a fixed coin list standing in for the volume-ranked perpetual universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.24, annual return: 0.3474, annual vol: 0.27
- Where: Table 2, Panel B, 'Standalone Momentum (MOM)', p. 7: Top-30 point-in-time quartile, Feb 2020 to Nov 2026, net of 5 bps one-way costs and funding. The annual return is the CAGR.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Strictly Causal Eligibility, p. 4); our own choice: Using all eligible coins of a fixed list instead of the top 30 by volume.
- Rule 2: found in the paper (Section 3, equation (1) and following text, p. 5)
- Rule 3: found in the paper (Algorithm 1, step 3, p. 6)
- Rule 4: found in the paper (Algorithm 1, step 3, p. 6); our own choice: Fractional slot when a quarter of the universe is not a whole number.
- Rule 5: found in the paper (Section 3, p. 5)
- Rule 6: found in the paper (Section 2.2, Drift-Adjusted Turnover & Equal Gross Exposure, p. 5)

## Notes from extraction to coding
Compute everything statelessly from the price history: for each of the last 7 days s = d-6..d, build that day's eligibility, ranks and quartile weights using only data up to s, then average the seven weight vectors (a day with fewer than 4 eligible coins contributes zeros), and rescale the positive and negative sides separately to +0.5 and -0.5. If either side is empty, hold nothing.

Do not forward-fill missing closes when testing eligibility or computing returns. A coin with no close on day s is not eligible on s. It may still appear in the average through earlier tranches; if it has no close on d, set its weight to 0 before rescaling.

Scaled rank = 2*(avg_rank-1)/(N-1) - 1, with ascending ranks so the highest return is +1.

Fractional quartile: walk down the groups of tied scores from the top, giving each coin in a group 1 slot while the whole group fits. The first group that does not fit shares the remaining slots equally. Leg weight = slots_i/(0.25*N)*0.5. Mirror this for the bottom leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review funding-carry-momentum-perp-dong-2026 --match yes` (or `--match no --note "..."`)
