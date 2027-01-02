# G10 Carry-to-Risk: Four Best Pairs out of Fourteen (`carry-to-risk-vesilind-2006`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The profitability of simple trading strategies exploiting the forward premium bias in foreign exchange markets and the time premium in yield curves (Andres Vesilind, 2006). https://doi.org/10.23656/25045520/42006/0090
- Found by: openalex (`doi:10.23656/25045520/42006/0090`); text used: full text (https://haldus.eestipank.ee/sites/default/files/publication/en/WorkingPapers/2006/_wp_406.pdf), read in memory, references and proofs removed (3,470 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's final currency model (monthly carry-to-risk ranking over 14 G10 pairs) is fully defined and can be built with our forex data on the same pairs. The combined portfolio also needs non-US rate and bond futures we lack, so it is listed as a separate entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.53, annual return: None, annual vol: None
- Where: Section 3.2.2 text (results in Table 5): annualised Sharpe ratio of the whole risk-adjusted carry currency model, 14 pairs with four positions per month, trading costs deducted, 162-month test from December 1992 to June 2006.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2.2)
- Rule 2: found in the paper (Section 3.2.2, footnote 15)
- Rule 3: found in the paper (Section 3.2.2, footnote 15); our own choice: annualisation by the square root of 260
- Rule 4: found in the paper (Section 3.2.2); our own choice: ranking by absolute value and the tie-break order
- Rule 5: found in the paper (Abstract)
- Rule 6: found in the paper (Section 3.4); our own choice: expressing four equal nominal positions as 25% of NAV each
- Rule 7: found in the paper (Section 3.2.2)

## Notes from extraction to coding
Decide on the last weekday of each month. Compute returns from the pair's daily closes; 260 returns need 261 prices. Use the standard sample standard deviation (ddof=1). The carry is the engine's annual rate difference for the pair (base minus quote) on the decision date; its units only need to be consistent across pairs, as they affect ranking and sign only. Skip pairs with missing carry, too little history or zero volatility. A selected pair with exactly zero carry gets zero weight. Weights are +0.25 or -0.25 in the pair's own quoting convention (for example +0.25 on USD_JPY is long USD, short JPY). Pairs sharing a currency are kept as separate positions, with no netting or caps.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-to-risk-vesilind-2006 --match yes` (or `--match no --note "..."`)
