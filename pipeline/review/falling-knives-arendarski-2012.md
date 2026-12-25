# Buying Falling Knives (Deep Two-Year Losers) (`falling-knives-arendarski-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Tactical allocation in falling stocks: Combining momentum and solvency ratio signals (Piotr Arendarski, 2012). http://www.wne.uw.edu.pl/inf/wyd/WP/WNE_WP67.pdf
- Found by: openalex (`title:tactical allocation in falling stocks combining momentum and solvency ratio signals`); text used: open-access PDF (http://www.wne.uw.edu.pl/inf/wyd/WP/WNE_WP67.pdf), read in memory, references and proofs removed (1,121 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The entry signal (a stock lagging the S&P 500 by 50 points or more over 500 sessions) needs only prices, so the falling-stock contrarian idea can be tested on S&P 500 members. The paper's solvency-ratio filters need accounting data and are left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
A 500-session lookback needs 501 closes: compare the last row with the row 500 positions earlier. If there is less history than that, hold nothing. Drop stocks with NaN at either end; do not forward-fill across a missing current close. Exclude SPY from the candidate columns. Return SPY weight 0, or omit it. Each month return the full target weights, so names that no longer qualify are sold.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review falling-knives-arendarski-2012 --match yes` (or `--match no --note "..."`)
