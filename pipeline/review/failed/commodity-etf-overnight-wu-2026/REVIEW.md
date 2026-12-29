# Commodity ETFs: Long Overnight, Daytime Reversal (`commodity-etf-overnight-wu-2026`)

- Outcome: **failed** on 2026-12-29 (AI-generated, unverified)
- Paper: Overnight and Daytime Returns in Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing? (Zhefan Wu, Eugene Pinsky, 2026). https://doi.org/10.3390/commodities5040026
- Found by: openalex (`doi:10.3390/commodities5040026`); text used: full text (https://www.mdpi.com/2813-2432/5/4/26/pdf), read in memory, references and proofs removed (12,500 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only each ETF's opening and closing prices, and all nine funds are US-listed, so it can be run with the intraday engine. The paper names no single winner, so the entry uses Long/Reversal, the rule the authors single out for detailed comparison, in place of the overnight-only holding described from the abstract.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 5)
- Rule 2: found in the paper (Section 4.1, p. 8); our own choice: Selecting Long as the overnight rule among the five the paper tests
- Rule 3: found in the paper (Section 4.1, p. 8); our own choice: Selecting Reversal as the daytime rule among the five the paper tests
- Rule 4: found in the paper (Section 4.1, p. 8); our own choice: Also using cash when the return cannot be computed
- Rule 5: found in the paper (Section 4.2, p. 8); our own choice: Equal one-ninth allocation across the nine funds

## Notes from extraction to coding
Use two decision times each session: "close-1" and "close". One bar per day is enough for the open and close.
- At "close-1", return +1/9 for every fund with data. This fills at the close and starts the overnight leg.
- At "close", compute r = today's close / today's open - 1 for each fund and return -sign(r)/9. This fills at the next session's open and replaces the overnight position.
- Return the full target vector at both times, even if unchanged, so shorts and longs are reset to target.
- Use the same day's open and close, so splits do not affect the signal (USO had a reverse split in 2020).
- If a fund has no bar today, give it weight 0 at the "close" decision.
- Early-close days are handled by the close-relative times.
- On the first session, the daytime position is flat until a "close" decision has been made.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: no intraday data could be downloaded for ['DBP'] (check the tickers on Alpaca)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-etf-overnight-wu-2026 --match yes` (or `--match no --note "..."`)
