# One-Month Cross-Sectional Reversal in Futures (`reversal-futures-li-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Momentum and seasonality in Chinese stock markets (Bin Li, Judy Qiu, Yanhui Wu, 2010). https://research-repository.uwa.edu.au/en/publications/3a26e17a-6bbf-4b9d-a99a-02a6ed228a5c
- Found by: openalex (`title:momentum and seasonality in chinese stock markets#one-month-cross-sectional-reversal-in-futures`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/7117cc47-2bf6-41e6-bf50-f42b67fb4097/content), read in memory, references and proofs removed (2,980 characters)
- One of several strategies in this paper: One-month cross-sectional reversal in futures: The 1-month formation, 1-month holding contrarian rule on raw returns applied to futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F): each month-end buy the weakest past-month performers and short the strongest, equal-weighted.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a 1-month formation, 1-month holding decile contrarian rule on raw returns (buy past losers, sell past winners). It needs only monthly prices, so the authors' rule can be applied to a set of futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.12, annual vol: None
- Where: Section 4.1 text and Table 1 Panel A, K=1 (p. 28 and p. 32): the 1-1 raw-return contrarian strategy on Chinese A-shares earns about 1% a month, described as about 12% a year, not statistically significant. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole rule: the 17-futures universe replaces the paper's Chinese A-shares.
- Rule 2: found in the paper (Section 3.1, step (1), p. 26); our own choice: Using month-end closes. The paper's example uses J=3; J=1 is one of its stated formation periods.
- Rule 3: found in the paper (Section 3.1, step (2), p. 26); our own choice: Rounding 10% of 17 futures to a whole number, with at least one.
- Rule 4: found in the paper (Notes to Table 1, p. 29); our own choice: Scaling each side to 100% of NAV.
- Rule 5: found in the paper (Section 3.1, p. 26)

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month within the history passed in; the current decision date is the current month-end. A future is eligible only if it has a finite close at both month-ends; forward-fill at most a few sessions for isolated gaps. Group size k = max(1, floor(0.1*n + 0.5)), where n is the number of eligible futures. If n < 2, hold nothing. Break ties deterministically by the order of the instruments list (stable sort). Return zero weight for every non-selected future.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review reversal-futures-li-2010 --match yes` (or `--match no --note "..."`)
