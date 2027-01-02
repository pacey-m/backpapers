# One-Day Price Reversal across Cryptocurrencies (`crypto-daily-reversal-elbahrawy-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Wikipedia and Digital Currencies: Interplay Between Collective Attention and Market Performance (Abeer ElBahrawy, Laura Alessandretti, Andrea Baronchelli, 2019). https://arxiv.org/abs/1902.04517
- Found by: arxiv (`arxiv:1902.04517`); text used: full text (https://arxiv.org/html/1902.04517), read in memory, references and proofs removed (10,035 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's headline strategy needs Wikipedia page views, which we do not have, but the authors also state and test a price-based version of the same rule (a one-day reversal on the same cryptocurrencies) that daily crypto prices can reproduce.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (An investment strategy based on Wikipedia attention; Appendix Table A0)
- Rule 2: found in the paper (Data collection and preparation)
- Rule 3: found in the paper (Data collection and preparation); our own choice: The window for the average and standard deviation (all history up to the decision day).
- Rule 4: found in the paper (An investment strategy based on Wikipedia attention, baseline strategies)
- Rule 5: found in the paper (Caption of Figure 13); our own choice: Equal weighting across eligible coins and gross exposure of 100%.
- Rule 6: found in the paper (An investment strategy based on Wikipedia attention, baseline strategies)

## Notes from extraction to coding
Return a fresh full set of target weights on every calendar day (daily rebalance back to equal weight); the engine's next-close execution already gives the paper's t+1 entry and t+2 exit, so do not add an extra lag. Yahoo crypto volume is already in USD. The 100,000 USD condition is cumulative: once met, the coin stays tradable. The 2-standard-deviation filter applies only to the decision day's volume and is two-sided; use all non-missing volume observations from the start of the data, and skip the filter if there are fewer than 2 observations or the standard deviation is zero. A missing or zero volume on day t, or a missing close on t or t-1, means zero weight for that coin that day. If a ticker has no data or stops trading, simply leave it out of N. If no coin qualifies, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-daily-reversal-elbahrawy-2019 --match yes` (or `--match no --note "..."`)
