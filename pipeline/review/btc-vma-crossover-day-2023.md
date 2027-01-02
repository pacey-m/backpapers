# Bitcoin 5/20-Day Moving Average Crossover, Long-Short (`btc-vma-crossover-day-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Visualizing profitability: A heatmap approach to evaluate Bitcoin futures trading using VMA trading rules (Min-Yuh Day, Yensen Ni, Chinning Hsu, Paoyu Huang, 2023). https://doi.org/10.1016/j.heliyon.2023.e21376
- Found by: openalex (`doi:10.1016/j.heliyon.2023.e21376`); text used: full text (https://www.ncbi.nlm.nih.gov/pmc/articles/10598531), read in memory, references and proofs removed (8,589 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a moving-average crossover rule on Bitcoin futures, which daily BTC-USD closes can compute. We take VMA(5,20), the first version the authors define, long after a golden cross and short after a dead cross, as their trade counts imply.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Research design); our own choice: Equal-weighted simple averages of closes; the paper does not state the type of average.
- Rule 2: found in the paper (Section 3.1, MA and VMA trading rules); our own choice: Investing 100% of NAV.
- Rule 3: found in the paper (Section 3.1, MA and VMA trading rules; Table 2); our own choice: Reading the sell signal as a reversal into a short of 100% of NAV, inferred from Table 2's trade count and mean duration.
- Rule 4: our own choice: No resizing between crosses, keeping the position on a tie, and setting the first position from the current state of the averages.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade VMA(5,20), which belongs to the traditional baseline the authors set out to beat (GMBR 4.05%). Their main result is the heatmap design, which seeks the most profitable pair. Table 3's highest GMBR is 68.4% at short 45, long 115. Use 45/115-day averages. (the paper: "the objective of this study is to identify the outcome with the highest profitability")
- Rules hold cash after a dead cross. The dead cross is a sell signal on futures, and Table 2 shows reversal trading: (5,20) has 95 trades averaging 19 days, about 1,805 of 1,824 days, impossible for long-or-cash. Go long on golden cross and reverse to short on dead cross. (the paper: "when the SMA crosses the LMA upwards (downwards), a buy (sell) signal")

## Notes from extraction to coding
Use the 24/7 crypto calendar, so the windows count calendar days. Return 'no change' until 20 closes are available. Target weight is +1.0 in BTC-USD when SMA5 > SMA20 and -1.0 when SMA5 < SMA20. Send a new target only when the sign differs from the current position's sign; otherwise return 'no change', so the position is not resized between crosses. Treat equality with a tiny relative tolerance as 'no change'. The first decision takes its position from the current sign of SMA5 - SMA20 without waiting for a new cross.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-vma-crossover-day-2023 --match yes` (or `--match no --note "..."`)
