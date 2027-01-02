# Slow-Minus-Fast Time-Series Momentum across Futures Markets (`speed-momentum-guobuzaite-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Can Economic Factors Improve Momentum Trading Strategies? The Case of Managed Futures during the COVID-19 Pandemic (Renata Guobužaitė, Deimantė Teresienė, 2021). https://doi.org/10.3390/economies9020086
- Found by: openalex (`doi:10.3390/economies9020086`); text used: full text (https://www.mdpi.com/2227-7099/9/2/86/pdf?version=1622199681), read in memory, references and proofs removed (8,356 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors favour their 'speed' factor (long 9-12 month, short 1-3 month time-series momentum), which can be built from CME futures on most of their markets. Their regime-adjusted version does not define the 'down' state precisely enough to copy faithfully, so it is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.363, annual return: 0.043, annual vol: 0.117
- Where: Table 1, column 'Speed' Factor: 54 futures, January 2010 to December 2020.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methodology, data paragraph); our own choice: Which of the paper's futures are available; execution at the next close
- Rule 2: found in the paper (Section 3, text after Equation (3)); our own choice: 21 sessions per month
- Rule 3: found in the paper (Section 4.1, paragraph before Figure 3)
- Rule 4: found in the paper (Section 3, text after Equation (2)); our own choice: rbar as the simple 60-day average
- Rule 5: found in the paper (Section 3, Equation (1) and text after Equation (2)); our own choice: L counts only markets with enough history; zero weight when volatility is zero or missing
- Rule 6: our own choice: The whole rule: gross exposure capped at 2 by proportional scaling

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade plain ATSMOM over all 10–260-session lookbacks, the paper's weakest version. Its preferred strategy builds on the 'speed' factor: long the long-term signal (9–12 month lookbacks, about 189–260 sessions), short the short-term signal (1–3 months, about 21–63). Each market's signal should be long-term average minus short-term average, keeping the volatility scaling. (the paper: "the positions with “long-term” momentum are bought (long position)")
- The regime switch, the paper's headline result (Sharpe 0.805 against 0.027 for plain ATSMOM), is missing. In 'down' or distressed states, go long both momentum factors (long-term plus short-term signal); otherwise hold long-term minus short-term. Identify the state with a Markov-switching model on S&P 500 returns, fitted on past data, and/or VIX above 30. (the paper: "allow for the long position in both “long-term” and “short-term” momentum factors")

## Notes from extraction to coding
Use price ratios P(D)/P(D-t) - 1 on the back-adjusted series for the lookback signs, and simple daily returns for the volatility. Each market needs 253 closes (252-session lookback). Compute over each market's own non-missing closes up to D. Both lookback ranges are inclusive (64 long-term lookbacks, 43 short-term ones). Do not halve the difference of the two signals and do not apply a sign to it. The weight index k = 0 is the most recent return (the decision day). Do not floor the volatility or add any smoothing: only guard against zero or NaN (weight 0). The signal uses data through D and fills at the D+1 close, which matches the paper's two-day lag, so add no extra lag. Apply the gross cap after computing all weights; leave a tiny margin (for example 1.999999) if floating-point rounding could breach 2. RTY=F may have a shorter history than the other contracts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review speed-momentum-guobuzaite-2021 --match yes` (or `--match no --note "..."`)
