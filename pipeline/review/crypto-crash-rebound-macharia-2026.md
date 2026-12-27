# Crypto Rebound After a One-Day Crash (`crypto-crash-rebound-macharia-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The Merchant's Ledger of the Market: What One Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and Time (Derrick Macharia, 2026). https://doi.org/10.5281/zenodo.25613656
- Found by: openalex (`doi:10.5281/zenodo.25613656#crypto-rebound-after-a-crash`); text used: open-access PDF (https://zenodo.org/records/25613657/files/The_Merchants_Ledger_of_the_Market_v1.0.pdf), read in memory, references and proofs removed (2,241 characters)
- One of several strategies in this paper: Crypto rebound after a crash: Daily on large crypto pairs: buy a coin after an unusually large one-day fall and hold it for a short fixed period, otherwise stay in cash. The paper reports that this won in 2020-2026 but lost in 2017-2020.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states that buying coins after a crash was tested and failed on unseen earlier data, and the signal needs only daily crypto closes. It gives no parameters, so the thresholds are our assumptions. It differs from the main gotobi yen entry in signal, market and horizon.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The function can be stateless: rebuild the crash signals for days t-3 to t from the price window, giving active(t) from days t-2..t and active(t-1) from days t-3..t-1. Return 'no change' when the two sets are equal. On the very first decision, if the active set is non-empty and you can tell no positions are held, return the target weights; an empty set can simply be all zeros or no change. A missing close makes the returns that depend on it missing (do not forward-fill), so that coin has no signal there. If s(t) is zero or NaN, there is no signal. The earliest signals are possible around mid-December 2017 for coins whose history starts on 2017-11-09.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-crash-rebound-macharia-2026 --match yes` (or `--match no --note "..."`)
