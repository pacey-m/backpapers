# RSI(2) Pullback in an Uptrend on the Nasdaq-100 (QQQ) (`intraday-breakout-overnight-qqq-nozaki-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Time-Sharing Intraday Momentum and Overnight Anomalies on the Nasdaq-100: An Evaluation on Pre-2019 Data (Akihiro Nozaki, 2026). https://doi.org/10.5281/zenodo.25528851
- Found by: openalex (`doi:10.5281/zenodo.25528851#rsi-2-pullback-on-multi-asset-futures`); text used: full text (https://zenodo.org/records/25528852/files/Nasdaq100_Momentum_Pre2019_rev2.pdf), read in memory, references and proofs removed (2,693 characters)
- One of several strategies in this paper: RSI(2) pullback on multi-asset futures: Apply the paper's daily RSI(2) < 10 entry above the 200-session mean, with exit above the 3-session mean and volatility-based sizing, to futures such as ZN=F, ZB=F, GC=F, CL=F, HG=F, ZS=F, LE=F, 6E=F and 6J=F, rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's RSI(2) pullback component is fully defined on QQQ, and its closing entries, exits and opening gap exit can all be tested with intraday ETF data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2)
- Rule 2: found in the paper (Appendix I.3, Swing priority and quantity); our own choice: Decision times 09:31 and one minute before the close, forced by the engine
- Rule 3: found in the paper (Appendix I.3, RSI(2))
- Rule 4: found in the paper (Appendix I.3, RSI(2))
- Rule 5: found in the paper (Section 4.2)
- Rule 6: found in the paper (Appendix I.3, swing priority table, row 1)
- Rule 7: found in the paper (Appendix I.3, Volatility)
- Rule 8: found in the paper (Appendix I.3, Gap and partial exit)
- Rule 9: found in the paper (Appendix I.3, Gap and partial exit)
- Rule 10: found in the paper (Appendix I.3, Swing priority and quantity)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade nine Treasury, metal, energy, agricultural and currency futures in one-ninth slices. The paper's RSI(2) trade is QQQ only and has no multi-asset version; these markets are not close substitutes. QQQ is available: apply the rule to QQQ alone at its full exposure (up to 2x), without dividing by nine. (the paper: "Buy QQQ at the close when RSI(2) < 10")

## Notes from extraction to coding
Decision times are "09:31" and "close-1", which also covers early-close days. Today's open is the open of the 09:30 bar. A session's daily open and close are its first bar's open and its last bar's close. The history must cover at least 201 sessions.

Rebuild the state on each call by replaying the rules over past sessions, starting flat at the first date with 200 closes: in each session apply the gap exit first, then at the close the exit, the halving or the entry. This gives the entry day, entry close, entry weight and whether it was halved. For past sessions, use the same close-1 price for the signal tests if it is available, so the replay matches what was decided. On the first decision, adopt the reconstructed position.

At 09:31, return 'no change' unless the gap exit triggers. At close-1, return 'no change' unless there is an entry, exit or halving.

On the first session after entry, apply the exit check before the halving. Use simple returns and ddof=1. The pre-holiday test needs the next NYSE trading date: build the holiday calendar from its rules (New Year, MLK, Presidents' Day, Good Friday, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving, Christmas, with observed-day shifts). Do not look it up in future data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review intraday-breakout-overnight-qqq-nozaki-2026 --match yes` (or `--match no --note "..."`)
