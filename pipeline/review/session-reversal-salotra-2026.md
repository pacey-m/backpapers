# Twice-Daily Growth-Value Reversal of the Same Session a Day Earlier (`session-reversal-salotra-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262#twice-daily-growth-value-session-reversal`); text used: full text (https://www.mdpi.com/2227-9091/14/11/262/pdf), read in memory, references and proofs removed (12,962 characters)
- One of several strategies in this paper: Twice-daily growth-value session reversal: Intraday rule on the six US growth and value ETF pairs: for each of the overnight and daytime sessions, hold the style that lagged in the same session on the preceding day, switching near the open and near the close. The paper treats this as a diagnostic.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right: Appendix B defines variant S, which reverses the same session of the preceding day, and that is the strategy this entry covers. It needs only open and close prices of US style ETFs, which the intraday engine has.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.02, annual return: None, annual vol: None
- Where: Appendix B, Table A2, column 'S 2 bps', row R1000 (IWF/IWD), US calendar from 2 January 2002. Single pair only; our portfolio combines six pairs. The other pairs at 2 bps are -0.08, -0.08, 0.01, -0.04 and -0.08, and R1000 at 0 bps is 0.54.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.4, Session Diagnostics); our own choice: Equal 1/6 slices combining the six pairs into one portfolio
- Rule 2: found in the paper (Appendix B, Table A2 note)
- Rule 3: found in the paper (Appendix B, Table A2 note)
- Rule 4: found in the paper (Section 1, Introduction)
- Rule 5: found in the paper (Section 3.3, Returns and Additional Factors); our own choice: Computing the session returns from 1-minute bar prices
- Rule 6: found in the paper (Section 4.1, Signals and Observation Time); our own choice: Half-and-half holding until a pair's first signal, and keeping the holding when data are missing

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade variant P, reversing the session just ended. This entry covers variant S (same session, preceding day). The daytime position should reverse yesterday's open-to-close value-minus-growth spread. The overnight position, set at today's close, should reverse the latest completed overnight spread (prior close to today's open). (the paper: "P follows the preceding session, and S follows the same session on the preceding day.")

## Notes from extraction to coding
Use 1-minute bars with decision times "close-1" and "close". At "close-1" (fills at today's close), use overnight spread = today's first regular-session bar open / previous session's last bar close - 1, value minus growth. At "close" (fills at the next session's open), use daytime spread = today's last bar close / today's first bar open - 1, value minus growth. Each decision returns the full target for all six pairs: 1/6 on the chosen ETF and 0 on the other. Early-close days use their own last bar. A spread counts as zero if its absolute value is below 1e-12; then keep that pair's current holding. If an ETF has no bar for the session's first minute, use the open of its first available bar that day; if it has no bar at all, keep the current holding.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review session-reversal-salotra-2026 --match yes` (or `--match no --note "..."`)
