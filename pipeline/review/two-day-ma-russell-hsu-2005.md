# Two-Day Moving Average Rule on the Russell 2000 (`two-day-ma-russell-hsu-2005`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Re-Examining the Profitability of Technical Analysis with White’s Reality Check (Po‐Hsuan Hsu, Chung‐Ming Kuan, 2005). https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf
- Found by: openalex (`title:re examining the profitability of technical analysis with whites reality check`); text used: full text (https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf), read in memory, references and proofs removed (5,779 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states its winning trading rules and reports their returns, and the 2-day moving-average rule on the Russell 2000 needs only prices. IWM holds the same index, and a decision one minute before the close keeps the paper's same-close timing.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.71, annual return: 0.372, annual vol: None
- Where: Sharpe 2.71: Table 2, Russell 2000, 1990-2000, gross of costs, for the 2-day MA with a 0.001 band (no Sharpe is given for the no-band rule used here). Annual return 0.372: Table 5, Russell 2000, 11-year average of the no-band rule with 0.05% one-way costs (0.471 before costs).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3, discussion of Table 2)
- Rule 2: found in the paper (Section 4.1, Data); our own choice: Including today's close in the 2-day average, and deciding one minute before the close.
- Rule 3: found in the paper (Section 2, White's Reality Check); our own choice: The paper leaves the moving-average crossover direction to Sullivan et al.; long above the average is assumed.
- Rule 4: found in the paper (Section 2, White's Reality Check); our own choice: Short below the average is the assumed convention; keeping the position on an unchanged price is ours.
- Rule 5: found in the paper (Table 2, note d)

## Notes from extraction to coding
Universe is ["IWM"], intraday, with a single decision time "close-1" (this also covers early-close days). P(t) is the close of the last completed bar at decision time. P(t-1) is the previous session's last price on the same adjusted basis, so that a dividend ex-date does not create a false down signal if adjustment data allow. If there is no previous close (first session of data), hold nothing. Return the +1 or -1 target each day; return no change only when P(t) equals P(t-1).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review two-day-ma-russell-hsu-2005 --match yes` (or `--match no --note "..."`)
