# Williams %R(10) Oversold Dip Buy on QQQ (`williams-r-dip-rane-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Legends Versus the Index: A Preregistered Backtest of Famous Traders' Published Rules (Sharven Rane, 2026). https://doi.org/10.5281/zenodo.24966072
- Found by: openalex (`doi:10.5281/zenodo.24966072`); text used: full text (https://zenodo.org/records/24966073/files/legends-vs-index.pdf), read in memory, references and proofs removed (7,275 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right: the paper's headline result is %R(10) below -90 with a prior-high exit on QQQ alone, at 100% of equity, so the four-ETF split is removed. The rule is complete apart from the optional 200-day filter, which the paper's name for this configuration does not mention.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.91, annual return: None, annual vol: None
- Where: Table 2 (Williams %R row) and Section 6: %R(10) < -90 on QQQ, exit above prior high, discovery window 2000-2016, 1x costs, idle cash at zero. Table 3 gives 0.53 for the same rule in validation, 2017 to June 2024.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6, Results (sizing in Table 1: 100% of equity, one position))
- Rule 2: found in the paper (Table 1, Williams %R sheet); our own choice: The standard Williams %R formula, which the paper does not write out.
- Rule 3: found in the paper (Table 3, first row); our own choice: No 200-day filter: the paper calls it optional and does not mention it for this configuration.
- Rule 4: found in the paper (Table 3, first row)
- Rule 5: found in the paper (Table 1, Williams %R sheet, made mechanical column)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules split capital into four 25% sleeves on SPY, QQQ, IWM and DIA. The paper's headline %R(10), below -90, prior-high exit result is QQQ alone, with 100% of equity in one position (Table 1, Table 3, Section 6). Nothing forces the change. Trade only QQQ at 100%. (the paper: "Larry Williams’ %R(10) dip buy on QQQ is the")

## Notes from extraction to coding
Use intraday mode with one bar per day and a single decision time "close", so that orders fill at the next day's open. Do not use D mode: it lacks highs and lows and would fill at the next close. The 10-session window includes the current bar. The previous session's high is the bar before the current one. If the 10-day high equals the 10-day low, give no entry signal. A flat position checks only the entry and a long position only the exit, so there is no sell and rebuy at the same open. The exit can trigger at the close of the entry day. Return 'no change' when the state does not change. Need at least 10 bars before the first signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review williams-r-dip-rane-2026 --match yes` (or `--match no --note "..."`)
