# Interwar Currency Momentum: Two Recent Winners minus Two Recent Losers (`fx-momentum-accominotti-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589#g10-currency-momentum`); text used: full text (https://eprints.lse.ac.uk/64722/1/Accominotti_If%20you%20are%20so%20smart.pdf), read in memory, references and proofs removed (11,322 characters)
- One of several strategies in this paper: G10 currency momentum: Monthly, rank the nine G10 currencies versus USD by trailing 3-month return; long the top 3 and short the bottom 3 pairs, equal-weighted, using the ECB daily reference rates.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its own momentum rule in full: rank currencies on last month's spot appreciation, buy the top two, sell the bottom two, and rebalance monthly. It can be applied unchanged to the G10 currencies with the engine's daily forex data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.47, annual return: 0.092, annual vol: 0.1972
- Where: Table 3, Panel A (January 1920 to July 1939), MOM column after transaction costs: one-month momentum, two high minus two low, nine interwar currencies; log excess returns.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'Profitability of Technical Currency Strategies', p. 15); our own choice: Replacing the nine interwar currencies with the ten G10 currencies
- Rule 2: found in the paper (Appendix, 'Ranking Currencies'); our own choice: US dollar as numeraire instead of sterling (does not change the ranking)
- Rule 3: found in the paper (Appendix, 'High minus Low Strategies')
- Rule 4: found in the paper (Appendix, 'High minus Low Strategies')
- Rule 5: found in the paper (Appendix, 'High minus Low Strategies')

## Notes from extraction to coding
Month-end price is the close on the last session of each calendar month. Make no decision (zero weights) until two month-ends are available. Break exact ties deterministically by currency code in alphabetical order (stable sort). When the US dollar is in High or Low, do not redistribute its 50% to other currencies; the pair gross exposure is then 1.5 instead of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-accominotti-2016 --match yes` (or `--match no --note "..."`)
