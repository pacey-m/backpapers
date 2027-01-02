# Five-Year Treasuries Only When the Curve Is Steep (136 bp Filter) (`term-spread-5y-filter-vesilind-2006`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The profitability of simple trading strategies exploiting the forward premium bias in foreign exchange markets and the time premium in yield curves (Andres Vesilind, 2006). https://doi.org/10.23656/25045520/42006/0090
- Found by: openalex (`doi:10.23656/25045520/42006/0090#yield-curve-filtered-long-5-year-government-bonds`); text used: full text (https://haldus.eestipank.ee/sites/default/files/publication/en/WorkingPapers/2006/_wp_406.pdf), read in memory, references and proofs removed (3,470 characters)
- One of several strategies in this paper: Yield-curve-filtered long 5-year government bonds: At each month start, hold long US and German 5-year government bond futures for the month only if the 5-year government yield exceeds the 1-month deposit rate by at least 136 bp; otherwise stay in cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and test this filtered long-only bond strategy, and its US leg can be built with a Treasury ETF and Yahoo yield indices. It is a loose copy because the German leg is missing, the short rate is a T-bill yield and an ETF replaces the future.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.91, annual return: None, annual vol: None
- Where: Section 3.3.2 text and Table 7: portfolio of US and German 5-year government bond futures with the 136 bp yield-curve filter, 1993 to mid-2006, with the effect of falling rates deducted.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3.2, yield-curve filter)
- Rule 2: found in the paper (Conclusions, second sub-model); our own choice: 13-week T-bill yield in place of the 1-month deposit rate; ^FVX as the 5-year yield
- Rule 3: found in the paper (Conclusions, second sub-model); our own choice: Position size of 100% of NAV; IEI in place of the futures
- Rule 4: found in the paper (Section 3.3.2, yield-curve filter)
- Rule 5: found in the paper (Section 3.3.1); our own choice: Using the latest earlier value when a yield is missing

## Notes from extraction to coding
^FVX and ^IRX are quoted in percent (for example 4.25 means 4.25%), so compare their difference with 1.36. Both are signal-only and must always have weight 0. Forward-fill each yield up to the decision date. Use a small tolerance (spread >= 1.36 - 1e-9). If either yield has no value at all, stay in cash. Return the target weight (1.0 or 0.0 in IEI) at every month-end. No lookback warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review term-spread-5y-filter-vesilind-2006 --match yes` (or `--match no --note "..."`)
