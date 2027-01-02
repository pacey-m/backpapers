# Bitcoin Power Law Annual Mean Reversion (`btc-powerlaw-annual-reversion-senel-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Bitcoin valuation through power law analysis: Evidence for long-term mean reversion and short-term momentum (Kerem Şenel, Faruk YILMAZ, 2026). https://doi.org/10.17261/pressacademia.2026.2034
- Found by: openalex (`doi:10.17261/pressacademia.2026.2034#bitcoin-power-law-annual-mean-reversion`); text used: full text (https://doi.org/10.17261/pressacademia.2026.2034), read in memory, references and proofs removed (6,437 characters)
- One of several strategies in this paper: Bitcoin power law annual mean reversion: BTC-USD with the same expanding-window power law deciles, held for 365 days in overlapping daily slices: long after days in decile 1 (best annual Sharpe ratio) or decile 5 (highest mean annual return), short after days in deciles 9 and 10 (weakest annual returns), cash otherwise. The paper measures this pattern and tests no trade, so the rule is ours.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports a one-year pattern across power law deciles, distinct from the weekly momentum entry, but tests no trade. On the reviewer's point, Table 7 does show positive mean returns in deciles 9 and 10, but the short stays because the library's pattern rule shorts returns the authors find lower than the rest, and this entry's brief asks for it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1); our own choice: Data start is limited to what the engine supplies.
- Rule 2: found in the paper (Section 3.2)
- Rule 3: found in the paper (Section 3.1)
- Rule 4: found in the paper (Section 3.3); our own choice: Ranking against past deviations only, and the minimum of 365 deviations.
- Rule 5: found in the paper (Section 4.5, Annual Horizon); our own choice: Buying deciles 1 and 5; the paper states no trade.
- Rule 6: found in the paper (Section 4.5, Annual Horizon); our own choice: Shorting these deciles, which the paper finds weaker than the rest but not negative on average, and holding cash in the others.
- Rule 7: found in the paper (Section 3.3); our own choice: Overlapping daily slices of 1/365 and daily rebalancing.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules short Bitcoin after deciles 9 and 10. The paper reports positive mean annual returns there (106.51%, 50.57%; Table 7), only weaker than other deciles, and tests no short. These deciles should give a zero signal (cash), leaving a long-or-cash rule. (the paper: "Deciles 9 and 10 generating the lowest mean and risk-adjusted returns")

## Notes from extraction to coding
Request the full available history. Compute the expanding regressions with cumulative sums, centring x (for example subtract 3.5) to avoid numerical cancellation, since the first windows span a very narrow range of x. Days since genesis = (date - 2009-01-03).days. Drop missing or non-positive closes before fitting. The first fair value is at the 10th observation, and the first decile at the 365th deviation.

Deciles of past days use only deviations up to that past day, so the signals of the previous 364 days can be recomputed at each decision from the history. The first decision in 2018 therefore already holds a full set of slices built from 2017 signals. Always divide by 365, even if fewer than 365 signals exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-powerlaw-annual-reversion-senel-2026 --match yes` (or `--match no --note "..."`)
