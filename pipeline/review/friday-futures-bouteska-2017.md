# Friday Effect Transferred to Non-Equity Futures (`friday-futures-bouteska-2017`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Financial market anomalies: evidence from Tunisia stock market (Ahmed Bouteska, Boutheina Regaieg, 2017). https://doi.org/10.18488/journal.1007/2017.7.9/1007.9.238.250
- Found by: openalex (`doi:10.18488/journal.1007/2017.7.9/1007.9.238.250#friday-effect-across-futures-markets`); text used: full text (https://archive.aessweb.com/index.php/5004/article/download/3990/6277), read in memory, references and proofs removed (6,613 characters)
- One of several strategies in this paper: Friday effect across futures markets: The same Friday-only holding rule applied daily to futures outside African equities: ZN=F, GC=F, CL=F, HG=F, ZC=F and 6E=F, equally weighted.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right that the paper tests Fridays only on the Tunisian equity index, with no futures. The entry is kept as a transfer of the paper's Friday rule, unchanged, to other markets, which this task allows, and is now labelled as such with low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The six futures markets and the equal weights.
- Rule 2: found in the paper (Section 4.4.2, p. 248); our own choice: Holding long over Friday only as the trading form of the finding, and applying it to futures.
- Rule 3: found in the paper (Section 4.1 Data, p. 242); our own choice: Execution timing: entry at the prior session's close and the two-session-ahead decision.
- Rule 4: our own choice: Flat on other days and no trade when Friday is a holiday.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper has no futures or cross-market Friday strategy: its day-of-week test covers only the TUNINDEX equity index. Treasury, gold, oil, copper, corn and euro futures are not close substitutes. Drop this basket entry, or restrict the Friday rule to the closest available equity-index proxy.

## Notes from extraction to coding
Use only the decision date and a calendar; no price signal is needed. A scheduled NYSE session is a weekday that is not a holiday. Build the holiday rules deterministically with plain date arithmetic:
- New Year's Day: Jan 1, moved to Monday Jan 2 if it falls on Sunday, not observed if it falls on Saturday (Dec 31 stays a session).
- MLK Day, Presidents' Day, Memorial Day, Labor Day and Thanksgiving: the usual Monday or Thursday rules.
- Good Friday: two days before Easter Sunday.
- Juneteenth: from 2022, Jun 19; Saturday moves to Friday, Sunday moves to Monday.
- Independence Day (Jul 4) and Christmas (Dec 25): Saturday moves to Friday, Sunday moves to Monday.

Half-day sessions count as sessions. Do not hard-code unscheduled closures. Return an explicit weight vector on every decision date (never 'no change'). If an instrument has no price yet, give it weight 0 and keep the others at 1/6.

Thanksgiving week example: the Tuesday decision goes long (filled Wednesday close, earning Friday's return), and the Wednesday decision goes flat (filled Friday close).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review friday-futures-bouteska-2017 --match yes` (or `--match no --note "..."`)
