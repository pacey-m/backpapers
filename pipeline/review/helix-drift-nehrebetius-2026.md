# Helix Drift: Range-Filtered Mean Reversion in Major Currency Pairs (`helix-drift-nehrebetius-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: RiskAnalysisVector: a trade-filtering layer for rule-based crypto and FX strategies — a 12-month own-account study (Dom Inwestycyjny Nehrebetius S.A., 2026). https://doi.org/10.5281/zenodo.24573856
- Found by: openalex (`doi:10.5281/zenodo.24573856`); text used: full text (https://zenodo.org/records/24575385/files/report.pdf), read in memory, references and proofs removed (1,807 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The report defines four rule-based strategies, and the FX mean-reversion one (Helix Drift) has clear entry, filter and exit rules that can be tested on daily currency rates. The proprietary machine-learning filter and the central-bank meeting filter cannot be reproduced and are left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.669, annual vol: 0.149
- Where: Table 1, Helix Drift: own-account results from 2025-12-01 to 2026-11-26, gross of the profit-share fee, including the machine-learning filter. Volatility is annualised from 12 monthly returns. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.3, table notes); our own choice: Independent handling of each pair
- Rule 2: found in the paper (Section 5.1, Helix Drift); our own choice: Population standard deviation, today's close included
- Rule 3: found in the paper (Section 5.1, Helix Drift); our own choice: Close-only construction of ADX
- Rule 4: found in the paper (Section 5.1, Helix Drift); our own choice: No exit at the average; filter applies to entries only
- Rule 5: found in the paper (Section 5.1, Helix Drift); our own choice: Close-only ATR estimate, checked on closes, measured from the entry fill
- Rule 6: found in the paper (Section 5.1, Helix Drift); our own choice: Counting from the entry fill; no same-day re-entry
- Rule 7: found in the paper (Section 5.1, Helix Drift); our own choice: 1% risk level, gross cap of 1 with proportional scaling

## Notes from extraction to coding
Compute the Wilder indicators over all available history up to the decision date. Seed each smoothing with the simple mean of the first 14 values. If +DI + -DI is zero, set DX to 0. Require at least 100 sessions of history before trading. The ATR and target weight of an open trade must be recomputed from data as of the signal date, which is the session before the entry date. The stop reference is the engine's entry price. When any pair opens or closes, return the full weight vector for all three pairs: open trades keep their original signal-date target, then apply the gross cap of 1. Count the 6 sessions on the forex weekday calendar. Signs follow the pair: long USD_JPY means long dollars.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review helix-drift-nehrebetius-2026 --match yes` (or `--match no --note "..."`)
