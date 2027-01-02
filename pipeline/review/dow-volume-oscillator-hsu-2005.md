# Dow Volume Momentum Oscillator with 50-Day Holding (`dow-volume-oscillator-hsu-2005`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Re-Examining the Profitability of Technical Analysis with White’s Reality Check (Po‐Hsuan Hsu, Chung‐Ming Kuan, 2005). https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf
- Found by: openalex (`title:re examining the profitability of technical analysis with whites reality check#dow-volume-momentum-oscillator`); text used: full text (https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf), read in memory, references and proofs removed (5,779 characters)
- One of several strategies in this paper: Dow volume momentum oscillator: The paper's best DJIA rule by mean return (not significant). Take the 5-day average of the 250-day rate of change of DJIA share volume; go long when it crosses above +20% and short when it crosses below -20%, hold 50 days, then close. Daily, traded with DIA and using ^DJI volume.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper fully defines this rule, its best DJIA rule by mean return, and it needs only DJIA share volume and prices. Its volume signal, market and 50-session holding period are distinct from the two-day moving average entry on the Russell 2000.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.1467, annual vol: None
- Where: Table 2 and footnote 4: best DJIA rule by mean return (volume momentum, 5-day average of 250-day ROC, 20% level, 50-day hold), in-sample 1990-2000, before transaction costs; Reality Check p-value 0.39. No Sharpe ratio is given for this rule.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Data); our own choice: Trading DIA instead of the index and filling at the next session's close.
- Rule 2: found in the paper (Section 3.1); our own choice: Filling missing or zero volume with the last valid value.
- Rule 3: found in the paper (Section 3.1)
- Rule 4: found in the paper (Section 3.1)
- Rule 5: found in the paper (Section 3.1)
- Rule 6: found in the paper (Section 3.1); our own choice: Ignoring all signals during the holding period and allowing re-entry from the expiry session.
- Rule 7: found in the paper (Section 2)

## Notes from extraction to coding
Rebuild the position state on every call by walking forward through all sessions available up to the decision date, starting flat. Do not rely on stored state. Keep the entry session index and direction; the position is active while (current index - entry index) < 50, and new crossings are only checked when it is not active (including the session where the difference equals 50). Both O_{t-1} and O_t must be valid to test a crossing, so the first possible signal needs 256 sessions of volume. Return the DIA target (+1, 0 or -1) every session and 0 for ^DJI. Use the ^DJI volume series aligned to NYSE sessions, treating zeros as missing before forward-filling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dow-volume-oscillator-hsu-2005 --match yes` (or `--match no --note "..."`)
