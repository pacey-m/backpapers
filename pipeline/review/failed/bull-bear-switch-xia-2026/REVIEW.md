# Bull and Bear Regime Switching on the Shanghai Composite (20% Rise, 20% Fall) (`bull-bear-switch-xia-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Systematic identification of bear and bull markets for trading strategy design (Yifan Xia, 2026). https://doi.org/10.54254/3049-5768/2026.39743
- Found by: openalex (`doi:10.54254/3049-5768/2026.39743`); text used: full text (https://jfba.ewapub.com/article/view/39743.pdf), read in memory, references and proofs removed (1,759 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests its regime-switching rule on the Shanghai Composite itself (Section 4.6, Table 8, 20% rise and 20% fall), which can be copied closely with daily index closes and a US-listed A-share ETF. The headline Section 5 version holds a pool of active Chinese funds we have no data on, so it is listed as a separate, looser strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.18, annual return: None, annual vol: None
- Where: Table 8, Section 4.6: row λ1 = 0.20, column λ2 = 0.20, regime-switching rule applied to the SSE Composite Index, annualised and gross of transaction costs. The paper does not state the sample window for this table.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.6, Back-testing); our own choice: History starting in 2015 (the start of our data)
- Rule 2: found in the paper (Section 5.1, Signal timing and execution)
- Rule 3: found in the paper (Section 5.1, Signal timing and execution)
- Rule 4: found in the paper (Section 4.6, Table 8)
- Rule 5: found in the paper (Section 3.6, Table 3); our own choice: Initial phase and initial peak of the filter
- Rule 6: found in the paper (Section 4.6.4, and Section 5 for the cash position); our own choice: ASHR in place of the index; cash earns nothing
- Rule 7: found in the paper (Section 5.1, Signal timing and execution); our own choice: Execution at the next session's close

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules use 20% rise and 20% fall, taken from the index calibration grid (Table 8). The main trading strategy (Section 5) selects λ1=0.20, λ2=0.25 on 2016–2022 training data and holds it out of sample. This signal is computable: enter bull after a 20% rise, bear only after a 25% fall; ASHR can still stand in for the funds. (the paper: "The (0.20, 0.25) pair maximizes the Sharpe ratio in the training sample.")

## Notes from extraction to coding
000001.SS is signal only: its weight must always be 0. Drop NaN index values (Chinese holidays) before running the filter. Rebuild the phase on every call by looping over the whole index history from the first 2015 close up to the decision date (expanding window, no rolling truncation), so the result is deterministic and path-consistent. Request all available history, and do not require so much that the start moves past 2018. Bear switch: close < 0.80 * running peak. Bull switch: close > 1.20 * running trough. Update the running peak or trough with the current close, then check for a switch. At most one switch can occur per day. Returning the same target weight every day is fine.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bull-bear-switch-xia-2026 --match yes` (or `--match no --note "..."`)
