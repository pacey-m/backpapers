# Variable-Length Moving Average Rule on Malaysian Stocks (`vma-klci-nor-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Market efficiency and technical analysis during different market phases: further evidence from Malaysia (Safwan Mohd Nor, Guneratne B Wickremasinghe, 2017). https://doi.org/10.21511/imfi.14(2-2).2017.07
- Found by: openalex (`doi:10.21511/imfi.14(2-2).2017.07`); text used: full text (https://vuir.vu.edu.au/39742/1/imfi_2017_02cont2_Nor.pdf), read in memory, references and proofs removed (6,836 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests long-only moving-average rules on the Kuala Lumpur index and reports their returns. The signal can be computed exactly from ^KLSE and traded through a Malaysia ETF, which is a loose stand-in, so the copy is graded low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Moving average trading rules); our own choice: Taking the 60-day, no-band rule as the main version among those tested
- Rule 2: found in the paper (Section 2.2, Moving average trading rules); our own choice: No change when the two averages are exactly equal
- Rule 3: found in the paper (Section 2.3, Trading simulation, constraints and statistical tests); our own choice: One new 2% slice on each buy-signal day, up to 100% of capital, measured against current NAV
- Rule 4: found in the paper (Introduction, p. 360); our own choice: Closing all slices together on a sell signal
- Rule 5: found in the paper (Section 2.2, Moving average trading rules); our own choice: Not trading when the target is unchanged or there is no new index close

## Notes from extraction to coding
Work on the non-missing ^KLSE series. If the engine carries the last index value forward over Malaysian holidays, drop values exactly equal to the previous one so they are not counted as new days. Need at least 60 index closes; before that hold nothing.

The target weight can be rebuilt from history on every call: find the last day with MA3 < MA60, then count the later days with MA3 > MA60 (equal days add nothing), and set weight = min(50, count) * 0.02. This also gives the correct position at the first backtest date without stored state.

Return 'no change' when the target equals the target computed as of the previous session, except on the first call, where a non-zero target must be set. A missing ^KLSE value on the decision date means no change. EWM gets the weight; ^KLSE is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vma-klci-nor-2017 --match yes` (or `--match no --note "..."`)
