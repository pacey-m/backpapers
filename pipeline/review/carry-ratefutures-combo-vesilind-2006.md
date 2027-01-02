# Currency Carry-to-Risk Combined with Filtered Long Rate Futures (`carry-ratefutures-combo-vesilind-2006`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The profitability of simple trading strategies exploiting the forward premium bias in foreign exchange markets and the time premium in yield curves (Andres Vesilind, 2006). https://doi.org/10.23656/25045520/42006/0090
- Found by: openalex (`doi:10.23656/25045520/42006/0090#combined-fx-carry-to-risk-and-filtered-rate-futures-portfoli`); text used: full text (https://haldus.eestipank.ee/sites/default/files/publication/en/WorkingPapers/2006/_wp_406.pdf), read in memory, references and proofs removed (3,470 characters)
- One of several strategies in this paper: Combined FX carry-to-risk and filtered rate futures portfolio: The paper's final portfolio, rebalanced monthly: the carry-to-risk currency model gets half the risk. The other half is split equally between long third 3-month rate futures (US, euro area, UK, Canada, Australia; off the month after a base-rate rise) and long US and German 5-year bond futures (only when the 5-year yield minus the 1-month deposit rate is at least 136 bp).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests this combined portfolio, but its rate half needs non-US rate futures and central-bank base rates that cannot be used alongside the currency trades. The only part that can be copied faithfully is the 14-pair carry-to-risk model, which is already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.68, annual return: 0.0097, annual vol: None
- Where: Section 3.4 and Conclusions: the combined three-model portfolio, 1993 to mid-2006 (Sharpe 1.68). The 0.97% annual excess return is the unleveraged case. The paper removed the effect of the fall in interest rates from its rate-futures results.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules drop the policy-rate filter, so SOFR stays long through hiking cycles. The paper exits for the month after a base-rate rise. Proxy it from available data, e.g. stand aside after a hike-sized monthly rise in the short rate implied by front fed funds or SOFR futures (or the T-bill yield). (the paper: "if the base interest rate level was raised during the previous month")

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-ratefutures-combo-vesilind-2006 --match yes` (or `--match no --note "..."`)
